"""Japanese corrections at the level of the dictionary form, copied verbatim from the type keyness builders
(rebuild5.py: REMAP_JA, SURF_JA; lemmatize_freq.py: MERGE_JA). In the base they apply to tokens written in kana only
(the surface has no kanji): a word the game writes in kanji is read from its kanji."""
import re as _re
REMAP_JA = {'差す': ('刺す', r'sting|stab|pierc|jab|prick|piqu|stech|stach|stich'), '犯す': ('侵す', r'.'),
            '陰': ('影', r'shadow|ombre|schatten'), '跳ね': ('羽根', r'wing|feather|plum|aile|flügel|feder|schwinge'),
            '表わす': ('現す', r'appear|emerg|show|reveal|appar|surg|erschein|zeig|auftauch|manifest'),
            '触覚': ('触角', r'antenna|feeler|antenne|fühler'), '発破': ('葉っぱ', r'lea[fv]|feuill|blatt|blätt|laub|foliage'),
            'ゴースト': ('ゴースト〈名〉', r'haunter|spectrum|alpollo')}
SURF_JA = {'差す': lambda s, t: {'刺': '刺す', '挿': '挿す', '射': '射す', '指': '指す'}.get(s[:1]) or
                                ('刺す' if _re.search(r'sting|stab|pierc|jab|prick|piqu|stech|stach|stich', t, _re.I) and s[:1] in 'さ' else '差す'),
           '魂': lambda s, t: '玉' if s == 'たま' and _re.search(r'ball|sphere|orb|globe|boule|sphère|kugel', t, _re.I) else '魂'}
MERGE_JA={'詰め':'爪','略':'ほぼ','梁':'針','釜':'鎌','枉げて':'曲げる','玉玉':'タマタマ'}
