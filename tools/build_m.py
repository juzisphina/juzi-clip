"""Make the 橘子存片 phone page (docs/m/) from ClipSaver's phone page.

The two pages work the same way; this one is light orange, 繁體 first with a 简体 button.
Run after changing ../clip-saver/docs/m/index.html:
    python tools/build_m.py [path/to/clip-saver/docs/m]
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from clipsaver.hant import to_hant  # noqa: E402

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / 'clip-saver' / 'docs' / 'm'
OUT = ROOT / 'docs' / 'm'
OUT.mkdir(parents=True, exist_ok=True)
page = (SRC / 'index.html').read_text(encoding='utf-8')


def sub(old, new, text, count=1):
    if old not in text:
        raise SystemExit(f'not found in ClipSaver page: {old[:60]!r}')
    return text.replace(old, new, count)


# colours: warm light orange, same as the desktop app
page = re.sub(r':root \{ --bg:.*?--accent-line:rgba\(255,122,69,\.5\); \}', (
    ':root { --bg:#fff8f1; --panel:#ffffff; --panel-2:#fff6ee; --line:#f6e4d4; --line-2:#efd2bb; --ink:#4a3428; --muted:#9a7d6b; --faint:#c3a692;\n'
    '    --ok:#2f9e62; --bad:#e0483f; --quote:#3d8fd1; --card:#8a6ad8;\n'
    '    --accent:#ff8a3d; --accent-hi:#ff7a26; --accent-soft:rgba(255,138,61,.13); --accent-line:rgba(255,138,61,.45); }'), page, count=1, flags=re.S)
page = sub('.thumb { position: relative; background: #000;', '.thumb { position: relative; background: #fff0e3;', page)
page = sub('.item { background: var(--panel);', '.item { box-shadow: 0 6px 22px rgba(232,126,62,.10); background: var(--panel);', page)
page = sub('box-shadow: 0 6px 20px rgba(0,0,0,.4);', 'box-shadow: 0 6px 20px rgba(232,126,62,.25);', page)
page = page.replace('#0d0f13', '#fff8f1')
page = sub('content="black-translucent"', 'content="default"', page)

# names
page = sub('<title>ClipSaver</title>', '<title>橘子存片</title>', page)
page = sub('content="ClipSaver">', 'content="橘子存片">', page)
page = sub('<b>ClipSaver</b>', '<b>橘子存片</b>', page)
page = sub('<html lang="zh-CN">', '<html lang="zh-Hant">', page)
page = sub('<meta name="description" content="Save videos, GIFs and images from X and Threads on your phone.">',
           '<meta name="description" content="在手機上儲存 X / Threads 的影片、GIF 和圖片。">', page)

# texts: 简体 from ClipSaver's Chinese, 繁體 converted from it; no English
m = re.search(r"  zh: \{\n(.*?)\n  \},\n  en: \{\n.*?\n  \},\n", page, flags=re.S)
if not m:
    raise SystemExit('text block (zh / en) not found in ClipSaver page')
hans = re.sub(r' ?ClipSaver ?', '橘子存片', m.group(1))
hant = to_hant(hans)
# words this page needs that the app's converter does not have (Taiwan iPhone / Android wording)
for s, t in [('一项', '一項'), ('存儲影片 / 存儲圖像', '儲存影片 / 儲存影像'), ('相册', '相簿'),
             ('新增到主屏幕', '加入主畫面'), ('主屏幕', '主畫面'), ('安裝應用', '安裝應用程式')]:
    hant = hant.replace(s, t)
page = page[:m.start()] + f'  hant: {{\n{hant}\n  }},\n  hans: {{\n{hans}\n  }},\n' + page[m.end():]
page = sub('<button type="button" data-lang="zh">中</button><button type="button" data-lang="en">EN</button>',
           '<button type="button" data-lang="hant">繁</button><button type="button" data-lang="hans">简</button>', page)
page = sub("let lang = localStorage.getItem('lang') || (/^zh/i.test(navigator.language) ? 'zh' : 'en');",
           "let lang = localStorage.getItem('lang') === 'hans' ? 'hans' : 'hant';", page)
page = sub("document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';",
           "document.documentElement.lang = lang === 'hans' ? 'zh-Hans' : 'zh-Hant';", page)

(OUT / 'index.html').write_text(page, encoding='utf-8')
shutil.copy(SRC / 'gif.js', OUT / 'gif.js')
sw = (SRC / 'sw.js').read_text(encoding='utf-8').replace('clipsaver-m-', 'juziclip-m-')
(OUT / 'sw.js').write_text(sw, encoding='utf-8')
man = (SRC / 'manifest.webmanifest').read_text(encoding='utf-8')
man = man.replace('"name": "ClipSaver"', '"name": "橘子存片"').replace('"short_name": "ClipSaver"', '"short_name": "橘子存片"')
man = man.replace('Save videos, GIFs and images from X and Threads.', '儲存 X / Threads 的影片、GIF 和圖片。').replace('#0d0f13', '#fff8f1')
(OUT / 'manifest.webmanifest').write_text(man, encoding='utf-8')

try:
    from PIL import Image
    im = Image.open(ROOT / 'art' / 'icon-1024.png').convert('RGBA')
    for s in (180, 192, 512):
        im.resize((s, s), Image.LANCZOS).save(OUT / f'icon-{s}.png', optimize=True)
except ImportError:
    print('Pillow missing: icons not rebuilt')
left = sorted(set(re.findall(r'[一-鿿]', to_hant(hans))) & set('们这来对说时会还没进过发现问题请复级电载页错网设备数据开关后应该让给头点转试读'))
print('wrote', OUT, '| simplified chars left in 繁體:', ''.join(left) or 'none')
