import json
from pathlib import Path
import unittest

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

    def test_image_cells_use_render_time_platform_badges(self):
        badges = json.loads(Path('platform_badges.json').read_text())
        entries = json.loads(Path('data.json').read_text())
        images = json.loads(Path('images.json').read_text())
        unavailable = json.loads(Path('unavailable-previews.json').read_text())
        readme = Path('README.md').read_text()
        for icon in badges['icons'].values():
            svg = Path('images/platforms') / icon['file']
            self.assertTrue(svg.is_file(), f'missing {svg}')
            self.assertIn('not an official logo', svg.read_text())
        switch2 = [e for e in entries if e[0] == 'switch2']
        switch = [e for e in entries if e[0] == 'switch']
        self.assertTrue(switch2 and switch)
        for e in switch2:
            cell = self._image_cell(readme, e)
            self.assertIn('images/platforms/switch2.svg', cell)
            self.assertNotIn('images/platforms/switch.svg', cell)
        for e in switch:
            cell = self._image_cell(readme, e)
            self.assertIn('images/platforms/switch.svg', cell)
            self.assertNotIn('images/platforms/switch2.svg', cell)
        for name, key in [
            ('LBP-PSP-Decomp', 'psp'),
            ('ComfyShorts/Carnage-Heart-EXA-Decomp', 'psp'),
            ('simonizer2409/EverybodysTennis-Recomp', 'psp'),
            ('YuutaTsubasa/ChaotixRecompiled', '32x'),
            ('AksharDP/xc2-recomp', 'switch'),
            ('demerest/boogerman-pc', 'md'),
            ('Alien Trilogy: Remastered', 'ps1'),
            ('PocketLucho/Virtua-Tennis---Recompilation', 'arcade'),
            ('Virtua Fighter 2 decomp', 'arcade'),
            ('perfect-dark-pc-port/perfect_dark', 'n64'),
        ]:
            entry = next(item for item in entries if item[2] == name)
            cell = self._image_cell(readme, entry)
            self.assertIn(f'images/platforms/{key}.svg', cell)
            self.assertNotIn('images/platforms/pc.svg', cell)
            if key != 'ps1':
                self.assertNotIn('images/platforms/ps1.svg', cell)
        tooling = next(item for item in entries if item[2] == 'SwitchRECOMP-Dev/Switch2RECOMP')
        cell = self._image_cell(readme, tooling)
        self.assertIn('images/platforms/tooling.svg', cell)
        self.assertNotIn('images/platforms/switch2.svg', cell)
        missing_cover = 0
        with_cover = 0
        for e in entries:
            cell = self._image_cell(readme, e)
            icon_key = badges['overrides'].get(e[2], e[0])
            self.assertIn(f'images/platforms/{icon_key}.svg', cell)
            record = images.get(e[2])
            src = record[1] if isinstance(record, list) and len(record) >= 2 else ''
            has_cover = e[2] not in unavailable and bool(src) and (
                str(src).startswith('http') or (Path(src).is_file() and Path(src).stat().st_size >= 64)
            )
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


