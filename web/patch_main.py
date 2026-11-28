#!/usr/bin/env python3
"""
web/patch_main.py - Dynamic patcher for web/main.js.

Patches:
1. Desktop Mode toggle in Appearance settings.
2. Custom Models (OpenRouter / BYOM) persistent localStorage provider,
   enables custom model selection on Android (supportsCustomModels=true),
   and pre-populates token limit to 128000.
"""

import sys
import os
import re

def patch_desktop_mode(content):
    if "Desktop Mode" in content or "ag_desktop_mode" in content:
        print("[web-patch] Desktop Mode toggle already present in main.js")
        return content

    # 1. State hook injection pattern in Appearance component:
    hook_pattern = re.compile(r'(var\s+[A-Za-z0-9_$]+=[A-Za-z0-9_$]+!==3,\s*[A-Za-z0-9_$]+=[A-Za-z0-9_$]+!==2,\s*[A-Za-z0-9_$]+=[A-Za-z0-9_$]+=>\s*[A-Za-z0-9_$]+=>\{.*?\};)')
    hook_match = hook_pattern.search(content)

    # 2. JSX Theme element injection: find Theme element in Appearance
    theme_idx = content.find('{label:"Theme"')
    theme_match = None
    react_id = "A"
    if theme_idx != -1:
        window_start = max(0, theme_idx - 100)
        window_end = min(len(content), theme_idx + 500)
        window_text = content[window_start:window_end]
        theme_pattern = re.compile(
            r'([A-Za-z0-9_$]+)\.createElement\(([A-Za-z0-9_$]+),\{label:"Theme",.*?onSelect:[A-Za-z0-9_$]+\}\)'
        )
        theme_match = theme_pattern.search(window_text)
        if theme_match:
            react_id = theme_match.group(1)

    if not hook_match or not theme_match:
        print(f"[web-patch] Desktop Mode patterns not matched: hook={bool(hook_match)}, theme={bool(theme_match)}", file=sys.stderr)
        return content

    orig_hook = hook_match.group(1)
    injected_hook = (
        f"var [isDesktop,setIsDesktop]=(0,{react_id}.useState)(()=>{{"
        "try{if(window.Android&&typeof window.Android.isDesktopMode==='function')return window.Android.isDesktopMode();"
        "var s=localStorage.getItem('ag_desktop_mode');return s===null?!1:s==='true'}catch(_){return !1}});"
        f"var onDesktopToggle=(0,{react_id}.useCallback)(v=>{{"
        "setIsDesktop(v);try{localStorage.setItem('ag_desktop_mode',String(v));"
        "if(window.Android&&typeof window.Android.setDesktopMode==='function')window.Android.setDesktopMode(v)}catch(_){}},[]);"
        + orig_hook
    )

    # Detect switch and setting item components
    item_comp = "v3"
    switch_comp = "dX"
    re_idx = content.find('rightElement:')
    if re_idx != -1:
        re_window = content[max(0, re_idx - 150):min(len(content), re_idx + 150)]
        item_m = re.search(r'([A-Za-z0-9_$]+)\.createElement\(([A-Za-z0-9_$]+),\{label:[^,]+,description:[^,]+,rightElement:', re_window)
        if item_m:
            item_comp = item_m.group(2)
        sw_m = re.search(r'rightElement:[A-Za-z0-9_$]+\.createElement\(([A-Za-z0-9_$]+),\{checked:', re_window)
        if sw_m:
            switch_comp = sw_m.group(1)

    orig_theme = theme_match.group(0)
    injected_theme = (
        orig_theme
        + f',{react_id}.createElement({item_comp},{{label:"Десктопный режим",description:"Использовать десктопный размер экрана и User-Agent для рабочей области",'
        + f'rightElement:{react_id}.createElement({switch_comp},{{checked:isDesktop,onCheckedChange:onDesktopToggle}})}})'
    )

    content = content.replace(orig_hook, injected_hook, 1)
    content = content.replace(orig_theme, injected_theme, 1)
    print("[web-patch] Successfully patched Desktop Mode toggle into main.js")
    return content


def patch_custom_models(content):
    if "agy_custom_models" in content:
        print("[web-patch] Custom models patch already present in main.js")
        return content

    # 1. Patch cCb provider to support local persistence via localStorage and enable custom models
    ccb_pattern = re.compile(r'var cCb=.*?supportsCustomModels:n\},a\)\)\};', re.DOTALL)
    ccb_match = ccb_pattern.search(content)

    if not ccb_match:
        print("[web-patch] WARNING: cCb pattern not found in main.js", file=sys.stderr)
        return content

    orig_ccb = ccb_match.group(0)
    patched_ccb = (
        'var cCb=({children:a})=>{var b=ck(),c=Gka(),e=Nj(c),'
        '[f,g]=(0,A.useState)(e.lastSelectedAgentModel),'
        'h=(0,A.useCallback)(r=>{g(r);c.pushUpdate({type:"setLastSelectedAgentModel",model:r})},[c]),'
        'k=(0,A.useCallback)(r=>{c.pushUpdate({type:"setLastModelDefaultOverrideVersionId",versionId:r})},[c]),'
        '{customModelsFeature:l}=(0,A.useContext)(xk);'
        'l=l?.customModelsProvider;var m=Pj(l),'
        '[customMap,setCustomMap]=(0,A.useState)(()=>{'
        'try{var raw=localStorage.getItem("agy_custom_models");'
        'if(raw){var parsed=JSON.parse(raw);if(parsed&&typeof parsed==="object")return parsed}}catch(_){}'
        'return m?.customModels??bCb}),'
        'pushCustomModelsUpdate=(0,A.useCallback)(action=>{'
        'try{if(l&&typeof l.pushUpdate==="function")l.pushUpdate(action)}catch(_){}'
        'setCustomMap(prev=>{'
        'var next={...(prev||{})};'
        'if(action.type==="addCustomModel"){next[action.label]=action.modelInfo}'
        'else if(action.type==="editCustomModel"){if(action.oldLabel&&action.oldLabel!==action.label)delete next[action.oldLabel];next[action.label]=action.modelInfo}'
        'else if(action.type==="removeCustomModel"){delete next[action.label]}'
        'try{localStorage.setItem("agy_custom_models",JSON.stringify(next))}catch(_){}'
        'return next})},[l]),'
        'q=(0,A.useMemo)(()=>({customModels:customMap}),[customMap]),'
        'n=!0;'
        'return A.createElement(JX.Provider,{value:{customModelsState:q,pushCustomModelsUpdate:pushCustomModelsUpdate}},'
        'A.createElement(fKa,{userStatus:b,lastSelectedAgentModel:f??e.lastSelectedAgentModel,setLastSelectedAgentModel:h,'
        'lastModelDefaultOverrideVersionId:e.lastModelDefaultOverrideVersionId,setLastModelDefaultOverrideVersionId:k,'
        'customModelsState:q,supportsCustomModels:n},a))};'
    )
    content = content.replace(orig_ccb, patched_ccb, 1)

    # 2. Patch Gzb dialog default token limit to 128000 (avoid disabled button when untouched)
    gzb_us_pattern = re.compile(r'(\bvar\s+\[k,l\]=\(0,A\.useState\)\(""\),\[m,n\]=\(0,A\.useState\)\(""\),\[q,r\]=\(0,A\.useState\)\()""(\))')
    if gzb_us_pattern.search(content):
        content = gzb_us_pattern.sub(r'\1"128000"\2', content, count=1)

    gzb_ue_pattern = re.compile(r'(\(0,A\.useEffect\)\(\(\)=>\{a\|\|\(l\(""\),n\(""\),r\()""(\),u\(!0\),w\(!0\),y\(!0\)\)\},\[a\]\);)')
    if gzb_ue_pattern.search(content):
        content = gzb_ue_pattern.sub(r'\1"128000"\2', content, count=1)

    print("[web-patch] Successfully patched Custom Models provider and dialog into main.js")
    return content


def patch_main(file_path):
    if not os.path.isfile(file_path):
        print(f"[web-patch] file not found: {file_path}", file=sys.stderr)
        return False

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    orig_len = len(content)
    content = patch_desktop_mode(content)
    content = patch_custom_models(content)

    if len(content) != orig_len:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

    return True


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "main.js")
    if not patch_main(path):
        sys.exit(1)
