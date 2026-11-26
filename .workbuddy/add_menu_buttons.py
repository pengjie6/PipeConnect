# -*- coding: utf-8 -*-
"""在 MainMenu.unity 的 MainMenuPanel 下新增 cebianBtn / jiliBtn 两个 Image 按钮"""
import re, os, shutil

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
PATH = os.path.join(ROOT, "Assets/Scenes/MainMenu.unity")
PANEL_RT = "757383901"
IMG_GUID = "fe87c0e1cc204ed48ad3b37840f39efc"
BTN_GUID = "4e29b1a8efbd4b44bb3f3716e73f07ff"

# (名称, 基准ID, sprite guid, anchor, pivot, pos, size)
SPECS = [
    ("cebianBtn", 8100000000000000101, "7592b427fbce39e43bcddb36c3c8dfac", (0, 1), (0, 1), (40, -40), (140, 140)),
    ("jiliBtn",   8100000000000000111, "a1f59b95a2fbc7d4f8c16019dd048f36", (1, 1), (1, 1), (-40, -40), (140, 140)),
]

GO_TPL = """--- !u!1 &{go}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: {rt}}}
  - component: {{fileID: {cr}}}
  - component: {{fileID: {img}}}
  - component: {{fileID: {btn}}}
  m_Layer: 5
  m_Name: {name}
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
"""

RT_TPL = """--- !u!224 &{rt}
RectTransform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_Children: []
  m_Father: {{fileID: {father}}}
  m_RootOrder: {order}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
  m_AnchorMin: {{x: {aminx}, y: {aminy}}}
  m_AnchorMax: {{x: {amaxx}, y: {amaxy}}}
  m_AnchoredPosition: {{x: {px}, y: {py}}}
  m_SizeDelta: {{x: {sw}, y: {sh}}}
  m_Pivot: {{x: {pvx}, y: {pvy}}}
"""

CR_TPL = """--- !u!222 &{cr}
CanvasRenderer:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_CullTransparentMesh: 0
"""

IMG_TPL = """--- !u!114 &{img}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {img_guid}, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  m_Material: {{fileID: 0}}
  m_Color: {{r: 1, g: 1, b: 1, a: 1}}
  m_RaycastTarget: 1
  m_Maskable: 1
  m_OnCullStateChanged:
    m_PersistentCalls:
      m_Calls: []
  m_Sprite: {{fileID: 21300000, guid: {sprite}, type: 3}}
  m_Type: 0
  m_PreserveAspect: 1
  m_FillCenter: 1
  m_FillMethod: 4
  m_FillAmount: 1
  m_FillClockwise: 1
  m_FillOrigin: 0
  m_UseSpriteMesh: 0
  m_PixelsPerUnitMultiplier: 1
"""

BTN_TPL = """--- !u!114 &{btn}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {btn_guid}, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  m_Navigation:
    m_Mode: 3
    m_SelectOnUp: {{fileID: 0}}
    m_SelectOnDown: {{fileID: 0}}
    m_SelectOnLeft: {{fileID: 0}}
    m_SelectOnRight: {{fileID: 0}}
  m_Transition: 1
  m_Colors:
    m_NormalColor: {{r: 1, g: 1, b: 1, a: 1}}
    m_HighlightedColor: {{r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}}
    m_PressedColor: {{r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 1}}
    m_SelectedColor: {{r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}}
    m_DisabledColor: {{r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 0.5019608}}
    m_ColorMultiplier: 1
    m_FadeDuration: 0.1
  m_SpriteState:
    m_HighlightedSprite: {{fileID: 0}}
    m_PressedSprite: {{fileID: 0}}
    m_SelectedSprite: {{fileID: 0}}
    m_DisabledSprite: {{fileID: 0}}
  m_AnimationTriggers:
    m_NormalTrigger: Normal
    m_HighlightedTrigger: Highlighted
    m_PressedTrigger: Pressed
    m_SelectedTrigger: Selected
    m_DisabledTrigger: Disabled
  m_Interactable: 1
  m_TargetGraphic: {{fileID: {img}}}
  m_OnClick:
    m_PersistentCalls:
      m_Calls: []
"""

txt = open(PATH, encoding="utf-8").read()

blocks = []
new_children = []
for i, (name, base, sprite, anchor, pivot, pos, size) in enumerate(SPECS):
    go, rt, cr, img, btn = base, base + 1, base + 2, base + 3, base + 4
    for fid in (go, rt, cr, img, btn):
        assert f"&{fid}" not in txt, f"fileID 冲突: {fid}"
    blocks.append(GO_TPL.format(go=go, rt=rt, cr=cr, img=img, btn=btn, name=name))
    blocks.append(RT_TPL.format(go=go, rt=rt, father=PANEL_RT, order=8 + i,
                                aminx=anchor[0], aminy=anchor[1], amaxx=anchor[0], amaxy=anchor[1],
                                px=pos[0], py=pos[1], sw=size[0], sh=size[1],
                                pvx=pivot[0], pvy=pivot[1]))
    blocks.append(CR_TPL.format(go=go, cr=cr))
    blocks.append(IMG_TPL.format(go=go, img=img, img_guid=IMG_GUID, sprite=sprite))
    blocks.append(BTN_TPL.format(go=go, btn=btn, btn_guid=BTN_GUID, img=img))
    new_children.append(f"  - {{fileID: {rt}}}\n")

# 1) 面板 children 追加
old_children = "  - {fileID: 182081220}\n"
assert txt.count(old_children) == 1, "children 锚点不唯一"
txt = txt.replace(old_children, old_children + "".join(new_children))

# 2) 新文档插到 SceneRoots 之前（没有则追加到末尾）
anchor = "--- !u!1660057539"
idx = txt.find(anchor)
payload = "".join(blocks)
if idx != -1:
    txt = txt[:idx] + payload + txt[idx:]
else:
    if not txt.endswith("\n"):
        txt += "\n"
    txt += payload

open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
print("已写入 MainMenu.unity")
for name, base, *_ in SPECS:
    print(f"  {name}: GO={base} RT={base+1} CR={base+2} Image={base+3} Button={base+4}")
