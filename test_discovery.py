import json
from pathlib import Path
import unittest

from target_systems import infer_entry

# Must stay aligned with render.py: game platforms, topic sections, and renderable game subsections.
PLATS = ['switch2', 'switch', 'nes', 'snes', 'md', 'saturn', 'gb', 'gba', 'n64', 'gc', 'wii', 'ds', '3ds', 'ps1', 'ps2', 'xbox', 'pc']
TOPICS = ['app', 'protocol', 'firmware', 'security', 'tooling', 'official']
GAME_SUBS = {'decomp', 'remake', 'tools'}
EN_HEAD = {
    'switch2': 'Nintendo Switch 2',
    'switch': 'Nintendo Switch',
    'nes': 'NES / Famicom',
    'snes': 'Super Famicom / SNES',
    'md': 'Mega Drive / Genesis',
    'saturn': 'Sega Saturn',
    'gb': 'Game Boy',
    'gba': 'Game Boy Advance',
    'n64': 'Nintendo 64',
    'gc': 'GameCube',
    'wii': 'Wii',
    'ds': 'Nintendo DS',
    '3ds': 'Nintendo 3DS',
    'ps1': 'PlayStation',
    'ps2': 'PlayStation 2',
    'xbox': 'Xbox / Xbox 360',
    'pc': 'PC / DOS / PC-98',
}

class DiscoveryContract(unittest.TestCase):
    def test_shared_platform_classification(self):
        entries = json.loads(Path('data.json').read_text())
        known = set(PLATS) | set(TOPICS)
        by_plat = {p: [] for p in PLATS}
        for e in entries:
            self.assertIn(e[0], known, f'unknown section: {e[2]}')
            if e[0] in by_plat:
                self.assertIn(e[1], GAME_SUBS, f'{e[2]} uses {e[1]!r}; game rows need decomp/remake/tools to render')
                by_plat[e[0]].append(e)

        switch2 = {e[2] for e in by_plat['switch2']}
        switch = {e[2] for e in by_plat['switch']}
        pc = {e[2] for e in by_plat['pc']}
        self.assertTrue(switch2, 'Switch 2 source-platform group must stay non-empty')
        self.assertTrue(switch, 'Switch source-platform group must stay non-empty')
        self.assertFalse(switch2 & switch, 'Switch 2 and Switch must remain distinct')
        self.assertFalse(switch2 & pc, 'Switch 2 games must not be filed under PC')
        self.assertFalse(switch & pc, 'Switch games must not be filed under PC')

        readme = Path('README.md').read_text()
        self.assertLess(readme.index('### Nintendo Switch 2\n'), readme.index('### Nintendo Switch\n'))
        self.assertLess(readme.index('### Nintendo Switch\n'), readme.index('### PC / DOS / PC-98\n'))
        self.assertRegex(readme, rf'\*\*{len(entries)} catalog entries · ')
        for p, rows in by_plat.items():
            if not rows:
                continue
            heading = f'### {EN_HEAD[p]}\n'
            self.assertIn(heading, readme, f'missing {p} heading')
            start = readme.index(heading)
            cuts = [i for i in (readme.find('\n### ', start + 1), readme.find('\n## ', start + 1)) if i >= 0]
            chunk = readme[start:min(cuts)] if cuts else readme[start:]
            for e in rows:
                self.assertIn(f'href="{e[3]}"', chunk, f'{e[2]} not listed under {EN_HEAD[p]}')

    def test_five_generated_views(self):
        for file in ['README.md','README.zh-CN.md','README.zh-TW.md','README.ja.md','README.ko.md']:
            s=Path(file).read_text()
            with self.subTest(file=file):
                self.assertIn('images/atlas-hero.webp',s)
                self.assertLess(s.index('### Nintendo Switch 2'),s.index('### PC / DOS / PC-98'))
                self.assertEqual(s.count('<details>'),s.count('</details>'))
                self.assertGreater(s.count('<details>'),1)
                # No table exceeds the preview limit unless inside a disclosure.
                import re
                depth=0
                for token in re.findall(r'<details>|</details>|<table>.*?</table>',s,re.S):
                    if token=='<details>': depth+=1
                    elif token=='</details>': depth-=1
                    elif depth==0: self.assertLessEqual(token.count('<tr><td>'),15)

    def test_catalog_tables_omit_uses_rea_column(self):
        headers = {
            'README.md': 'Uses rea',
            'README.zh-CN.md': '使用 rea',
            'README.zh-TW.md': '使用 rea',
            'README.ja.md': 'rea 使用',
            'README.ko.md': 'rea 사용',
        }
        for file, header in headers.items():
            text = Path(file).read_text()
            with self.subTest(file=file):
                self.assertNotIn(f'<th>{header}</th>', text)
                self.assertNotRegex(text, r'<td>✅ ')

    def test_catalog_tables_omit_image_source_column(self):
        import re
        columns = {
            'README.md': ('Image', 'Project', 'What you get', 'Image source'),
            'README.zh-CN.md': ('图片', '项目', '简介', '图片来源'),
            'README.zh-TW.md': ('圖片', '專案', '簡介', '圖片來源'),
            'README.ja.md': ('画像', 'プロジェクト', '概要', '画像の出典'),
            'README.ko.md': ('이미지', '프로젝트', '소개', '이미지 출처'),
        }
        for file, (img, proj, desc, src) in columns.items():
            text = Path(file).read_text()
            expected = f'<tr><th width="170">{img}</th><th>{proj}</th><th>{desc}</th></tr>'
            with self.subTest(file=file):
                self.assertIn(expected, text)
                self.assertNotIn(f'<th>{src}</th>', text)
                self.assertGreater(text.count(expected), 1)
                for table in re.findall(r'<table>.*?</table>', text, re.S):
                    header = re.search(r'<tr>(.*?)</tr>', table).group(1)
                    self.assertEqual(header.count('<th'), 3, f'{file} table header is not 3 columns')
                    self.assertNotIn(src, header)
                    for row in re.findall(r'<tr><td>.*?</tr>', table):
                        self.assertEqual(row.count('<td>'), 3, f'{file} table row is not 3 columns')

    def test_unavailable_previews_never_emit_broken_images(self):
        unavailable=json.loads(Path('unavailable-previews.json').read_text())
        self.assertGreaterEqual(len(unavailable), 8)
        for file in ['README.md','README.zh-CN.md','README.zh-TW.md','README.ja.md','README.ko.md']:
            text=Path(file).read_text()
            for record in unavailable.values():
                self.assertNotIn('src="'+record['original_image']+'"',text)
                self.assertIn('href="'+record['source']+'"',text)

    def test_collage_sits_above_contents_not_on_hero(self):
        for file in ['README.md','README.zh-CN.md','README.zh-TW.md','README.ja.md','README.ko.md']:
            text=Path(file).read_text()
            with self.subTest(file=file):
                self.assertIn('images/atlas-hero.webp', text)
                self.assertIn('images/hot-switch2-collage.webp', text)
                self.assertLess(text.index('images/atlas-hero.webp'), text.index('images/hot-switch2-collage.webp'))
                notice_at = text.index('> ')
                collage_at = text.index('images/hot-switch2-collage.webp')
                toc_at = text.index('## ')
                self.assertLess(notice_at, collage_at)
                self.assertLess(collage_at, toc_at)
                self.assertNotIn('<th>Uses rea</th>', text)
                self.assertNotIn('<th>Image source</th>', text)

    def test_duplicate_games_are_grouped_by_title_and_stars(self):
        readme = Path('README.md').read_text()
        groups = json.loads(Path('game_groups.json').read_text())['groups']
        names = {e[2] for e in json.loads(Path('data.json').read_text())}
        for group in groups:
            for project in group['projects']:
                self.assertIn(project, names, f'group {group["id"]} missing {project}')
            heading = f'#### {group["titles"]["en"]}\n'
            self.assertIn(heading, readme)
            start = readme.index(heading)
            nxt = [i for i in (readme.find('\n#### ', start + 1), readme.find('\n### ', start + 1)) if i >= 0]
            chunk = readme[start:min(nxt)] if nxt else readme[start:]
            for project in group['projects']:
                self.assertIn(project.split('/')[-1] if '/' in project and ' ' not in project else project, chunk)

        # Highest-star Mario Kart World project first inside its group.
        mkw = readme.index('#### Mario Kart World\n')
        block = readme[mkw:readme.find('\n#### ', mkw + 1)]
        self.assertLess(block.index('adriadam10/mkw-recomp'), block.index('elmonomalvad0/PortWorld-PS5'))
        self.assertLess(block.index('elmonomalvad0/PortWorld-PS5'), block.index('MIXIDtheSilly/kart-recomp'))

        s2 = readme.index('### Nintendo Switch 2\n')
        switch = readme.index('### Nintendo Switch\n')
        n64 = readme.index('### Nintendo 64\n')
        oot_s2 = readme.index('#### The Legend of Zelda: Ocarina of Time (2026 Switch 2 remake)\n')
        oot_n64 = readme.index('#### The Legend of Zelda: Ocarina of Time (N64)\n')
        dread = readme.index('#### Metroid Dread\n')
        self.assertLess(s2, oot_s2)
        self.assertLess(oot_s2, switch)
        self.assertLess(switch, dread)
        self.assertLess(dread, n64)
        self.assertLess(n64, oot_n64)
        self.assertNotIn('SwitchRECOMP-Dev/Switch2RECOMP', readme[s2:switch])
        tooling = readme.index('## Reverse-engineering tools\n')
        self.assertIn('SwitchRECOMP-Dev/Switch2RECOMP', readme[tooling:])
        self.assertIn('Dimi42FR/OcaDim', readme[s2:switch])
        self.assertNotIn('Dimi42FR/OcaDim', readme[n64:readme.index('### GameCube\n')])

    def test_image_cells_use_official_target_system_logos(self):
        targets = json.loads(Path('target_systems.json').read_text())
        entries = json.loads(Path('data.json').read_text())
        images = json.loads(Path('images.json').read_text())
        unavailable = json.loads(Path('unavailable-previews.json').read_text())
        readme = Path('README.md').read_text()
        self.assertFalse(list(Path('images/platforms').glob('*.svg')) if Path('images/platforms').exists() else [])
        for key, icon in targets['logos'].items():
            svg = Path('images/systems') / icon['file']
            self.assertTrue(svg.is_file(), f'missing {svg}')
            self.assertNotIn('not an official logo', svg.read_text())
        ios = (Path('images/systems') / targets['logos']['ios']['file']).read_text()
        self.assertIn('viewBox="0 0 70 125"', ios)
        self.assertNotIn('iOS', ios)
        web = (Path('images/systems') / targets['logos']['web']['file']).read_text()
        self.assertIn('HTML5 Logo Badge', web)
        self.assertNotIn('M108.382', web)
        self.assertNotIn('images/platforms/', readme)
        self.assertNotIn('src="images/systems/', readme)
        self.assertNotIn('<br><img', readme)

        mkw = next(item for item in entries if item[2] == 'adriadam10/mkw-recomp')
        cell = self._image_cell(readme, mkw)
        self.assertIn('images/badged/', cell)
        self.assertIn('width="160"', cell)
        self.assertEqual(cell.count('<img'), 1)
        self.assertIn('Windows', cell)
        self.assertIn('Linux', cell)
        self.assertNotIn('PlayStation 5', cell)

        kart = next(item for item in entries if item[2] == 'MIXIDtheSilly/kart-recomp')
        cell = self._image_cell(readme, kart)
        self.assertIn('images/badged/', cell)
        self.assertIn('Windows', cell)
        self.assertNotIn('Linux', cell)

        ps5 = next(item for item in entries if item[2] == 'elmonomalvad0/PortWorld-PS5')
        cell = self._image_cell(readme, ps5)
        self.assertIn('images/badged/', cell)
        self.assertIn('PlayStation 5', cell)
        self.assertNotIn('Windows', cell)

        tooling = next(item for item in entries if item[2] == 'SwitchRECOMP-Dev/Switch2RECOMP')
        cell = self._image_cell(readme, tooling)
        self.assertNotIn('images/badged/', cell)

        jadx = next(item for item in entries if item[2] == 'skylot/jadx')
        cell = self._image_cell(readme, jadx)
        self.assertNotIn('images/badged/', cell)

        missing_cover = 0
        with_cover = 0
        for e in entries:
            cell = self._image_cell(readme, e)
            record = targets['entries'][e[2]]
            img = images.get(e[2])
            src = img[1] if isinstance(img, list) and len(img) >= 2 else ''
            has_cover = e[2] not in unavailable and bool(src) and (
                str(src).startswith('http') or (Path(src).is_file() and Path(src).stat().st_size >= 64)
            )
            if record.get('systems'):
                self.assertIn('images/badged/', cell, e[2])
                self.assertEqual(cell.count('<img'), 1, e[2])
                self.assertNotIn('<br>', cell, e[2])
            if has_cover:
                with_cover += 1
                self.assertIn('width="160"', cell)
            else:
                missing_cover += 1
                self.assertNotIn('width="160"', cell)
        self.assertGreater(with_cover, 0)
        self.assertGreater(missing_cover, 0)

    def _image_cell(self, readme, entry):
        marker = f'href="{entry[3]}"'
        idx = 0
        while True:
            row_at = readme.index('<tr><td>', idx)
            end = readme.index('</tr>', row_at)
            row = readme[row_at:end]
            if marker in row:
                return row[len('<tr><td>'):row.index('</td>')]
            idx = end + 1


class TargetSystemEvidence(unittest.TestCase):
    def setUp(self):
        self.entries = json.loads(Path('data.json').read_text())
        self.descriptions = json.loads(Path('descriptions.json').read_text())

    def _infer(self, name):
        entry = next(item for item in self.entries if item[2] == name)
        return infer_entry(entry, self.descriptions)

    def test_mario_kart_world_uses_windows_linux_not_switch(self):
        self.assertEqual(self._infer('adriadam10/mkw-recomp')['systems'], ['windows', 'linux'])
        self.assertEqual(self._infer('MIXIDtheSilly/kart-recomp')['systems'], ['windows'])
        self.assertEqual(self._infer('elmonomalvad0/PortWorld-PS5')['systems'], ['ps5'])

    def test_tools_do_not_inherit_host_console_or_analysis_subject(self):
        self.assertEqual(self._infer('SwitchRECOMP-Dev/Switch2RECOMP')['systems'], [])
        self.assertEqual(self._infer('skylot/jadx')['systems'], [])
        self.assertEqual(self._infer('iBotPeaches/Apktool')['systems'], [])

    def test_android_runtime_not_android_source(self):
        self.assertIn('android', self._infer('Ptraaah/godhand-recompiled-android')['systems'])
        self.assertNotIn('android', self._infer('UniqueName54321/gd1recomp')['systems'])


class OverlayStrokeContrast(unittest.TestCase):
    def test_dual_hard_opaque_hook(self):
        from compose_badges import (
            ICON_H,
            STRIP_BG,
            _fit_height,
            outlined_icon,
            raster_logo,
            recolor_mark,
            stroke_colors,
        )

        for key in ['windows', 'linux', 'macos', 'android', 'ios', 'web', 'ps5']:
            body = recolor_mark(_fit_height(raster_logo(key, ICON_H * 3), ICON_H), key, STRIP_BG)
            invert, outer = stroke_colors(body)
            self.assertIn(outer, ((0, 0, 0), (255, 255, 255)), key)
            self.assertEqual(len(set(outer)), 1, key)
            im = outlined_icon(key)
            pixels = list(im.getdata())
            opaque_outer = sum(1 for p in pixels if p[:3] == outer and p[3] == 255)
            opaque_inner = sum(1 for p in pixels if p[:3] == invert and p[3] == 255)
            self.assertGreaterEqual(opaque_outer, 20, key)
            self.assertGreaterEqual(opaque_inner, 8, key)

        win_body = recolor_mark(_fit_height(raster_logo('windows', ICON_H * 3), ICON_H), 'windows', STRIP_BG)
        win_inv, win_outer = stroke_colors(win_body)
        self.assertEqual(win_outer, (0, 0, 0))
        self.assertGreater(win_inv[0], 180)
        self.assertLess(win_inv[2], 80)

    def test_recolor_keeps_shape_and_family(self):
        import colorsys
        from compose_badges import (
            ICON_H,
            _average_opaque,
            _fit_height,
            _hard_mask,
            _luma,
            raster_logo,
            recolor_mark,
        )

        for key in ['windows', 'linux', 'macos', 'android', 'ios', 'web', 'ps5']:
            orig = _fit_height(raster_logo(key, ICON_H * 3), ICON_H)
            light = recolor_mark(orig, key, (248, 248, 248))
            dark = recolor_mark(orig, key, (18, 18, 18))
            self.assertEqual(_hard_mask(orig).tobytes(), _hard_mask(light).tobytes(), key)
            self.assertEqual(_hard_mask(orig).tobytes(), _hard_mask(dark).tobytes(), key)

        win = _fit_height(raster_logo('windows', ICON_H * 3), ICON_H)
        win_orig = _average_opaque(win)
        win_light = _average_opaque(recolor_mark(win, 'windows', (248, 248, 248)))
        win_dark = _average_opaque(recolor_mark(win, 'windows', (18, 18, 18)))
        self.assertLess(_luma(win_light), _luma(win_orig))
        self.assertGreater(_luma(win_dark), _luma(win_light))
        h, s, _v = colorsys.rgb_to_hsv(*[c / 255 for c in win_light])
        self.assertGreater(s, 0.85)
        self.assertGreater(h * 360, 190)
        self.assertLess(h * 360, 225)

        apple_light = _average_opaque(
            recolor_mark(_fit_height(raster_logo('macos', ICON_H * 3), ICON_H), 'macos', (248, 248, 248))
        )
        apple_dark = _average_opaque(
            recolor_mark(_fit_height(raster_logo('macos', ICON_H * 3), ICON_H), 'macos', (18, 18, 18))
        )
        self.assertLess(_luma(apple_light), 50)
        self.assertGreater(_luma(apple_dark), 200)


