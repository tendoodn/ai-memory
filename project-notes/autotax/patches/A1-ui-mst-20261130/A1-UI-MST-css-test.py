"""Static selector/contrast checks on pinned relevant styles, not browser rendering."""
import pathlib,sys,re,math
import tinycss2,cssselect2
from lxml import html
root=pathlib.Path(sys.argv[1]);web=(root/'docs/web/web.css').read_text();theme=(root/'docs/web/theme-unified-v12.css').read_text();account=(root/'docs/web/account-contrast-r31.css').read_text();share=(root/'docs/web/mst-share-v1.css').read_text()
passed=failed=0

def run(name,fn):
 global passed,failed
 try: print('PASS',name,fn() or '');passed+=1
 except AssertionError as e: print('FAIL',name,str(e));failed+=1

def rules(css):
 for r in tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True):
  if r.type=='qualified-rule':
   sel=tinycss2.serialize(r.prelude).strip()
   d={x.lower_name:(tinycss2.serialize(x.value).strip(),x.important) for x in tinycss2.parse_declaration_list(r.content,skip_comments=True,skip_whitespace=True) if x.type=='declaration'}
   yield sel,d

def get(css,sel):
 a=[d for s,d in rules(css) if s==sel];assert len(a)==1,(sel,len(a));return a[0]

def resolve(v,palette):
 return re.sub(r'var\((--[\w-]+)(?:,([^)]*))?\)',lambda m:palette.get(m[1],m[2] or ''),v).strip()

def cascade(styles,markup):
 matcher=cssselect2.Matcher()
 for order,css in enumerate(styles):
  for sel,d in rules(css):
   try:
    for q in cssselect2.compile_selector_list(sel):matcher.add_selector(q,d)
   except cssselect2.SelectorError:pass # Unsupported pseudo-classes not relevant to static normal state.
 doc=cssselect2.ElementWrapper.from_html_root(html.fromstring(markup));result={}
 for e in doc.iter_subtree():
  props={};winner={}
  for specificity,order,pseudo,d in matcher.match(e):
   if pseudo:continue
   for p,(v,important) in d.items():
    # Treat background shorthand as resetting background-color; targeted blocks use solid colors.
    keys=[p]+(['background-color'] if p=='background' else [])
    for k in keys:
     rank=(important,specificity,order)
     if k not in winner or rank>=winner[k]:props[k]=v;winner[k]=rank
  if e.etree_element.get('id'):result[e.etree_element.get('id')]=props
 return result

def rgb(h):
 assert re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?',h),h
 h=h[1:];h=''.join(x*2 for x in h) if len(h)==3 else h
 return [int(h[i:i+2],16)/255 for i in (0,2,4)]
def lum(h):return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb(h)))
def contrast(a,b):
 x,y=sorted((lum(a),lum(b)));return (y+.05)/(x+.05)

def test_palette(mode,body):
 palette={k:v[0] for k,v in get(theme,f'html[data-at-theme="{mode}"]').items() if k.startswith('--')}
 markup=f'''<html data-at-theme="{mode}"><body class="{body}"><div class="search-card"><dialog open id="mstPermissionRequiredDialog" class="web-consent-dialog"><h2 id="title">Title</h2><p id="msg">Text</p><p id="hint" class="muted">Hint</p><div class="web-consent-actions"><a id="mstPermissionManageLink" class="web-grant-cta">Grant</a><button id="mstPermissionRequiredClose" class="outline">Close</button></div></dialog></div></body></html>'''
 props=cascade([web,theme,account],markup)
 def val(i,p):return resolve(props[i].get(p,''),palette)
 bg=val('mstPermissionRequiredDialog','background-color');assert bg==palette['--at-surface'],f'background {bg} expected {palette["--at-surface"]}'
 ratios=[]
 for i,expected in [('title','--at-ink'),('msg','--at-muted'),('hint','--at-muted')]:
  fg=val(i,'color');fill=val(i,'-webkit-text-fill-color');assert fg==palette[expected] and fill==fg,(i,fg,fill);ratio=contrast(fg,bg);assert ratio>=4.5,(i,ratio);ratios.append(f'{i}={ratio:.2f}')
 for i,expected in [('mstPermissionManageLink','#fff'),('mstPermissionRequiredClose',palette['--at-ink'])]:
  fg=val(i,'color');fill=val(i,'-webkit-text-fill-color');b=val(i,'background-color');assert fg==fill==expected,(i,fg,fill);ratio=contrast(fg,b);assert ratio>=4.5,(i,ratio);ratios.append(f'{i}={ratio:.2f}')
 return f'{bg}; '+', '.join(ratios)

for mode in ['light','dark']:
 for body in ['autotax-web-main','at-lite-page']:
  run(f'{mode} {body}: theme surface + text-fill + 4.5:1 contrast',lambda mode=mode,body=body:test_palette(mode,body))

def hidden():
 p=cascade([share],'<html><body><dialog id="atShareMstDialog"><div id="atShareMstChoices"><label id="visible">visible</label><label hidden id="hidden">hidden</label></div><p hidden id="atShareMstSearchStatus">no match</p></dialog></body></html>')
 assert p['visible'].get('display')=='flex';assert p['hidden'].get('display')=='none';assert p['atShareMstSearchStatus'].get('display')=='none'
 return 'unfiltered row stays flex; hidden row and status are display:none'
run('filtered rows do not occupy space, no-match status hides',hidden)

def search_color(mode):
 pal={k:v[0] for k,v in get(account,f'html[data-at-ui-theme="{mode}"]').items() if k.startswith('--')}
 d=get(share,'#atShareMstSearch');bg=resolve(d['background'][0],pal);fg=resolve(d['color'][0],pal);assert contrast(bg,fg)>=4.5;assert d['width'][0]=='100%' and d['box-sizing'][0]=='border-box';return f'{fg}/{bg}: {contrast(fg,bg):.2f}:1'
for mode in ['light','dark']:run('search field '+mode+' palette and width',lambda mode=mode:search_color(mode))
print(f'TOTAL {passed} PASS {failed} FAIL — static normal-state cascade of relevant pinned CSS, not full-page or Chrome rendering');sys.exit(bool(failed))
