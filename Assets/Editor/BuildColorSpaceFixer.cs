using UnityEditor;
using UnityEngine;

/// <summary>
/// 抖音小游戏固定走 WebGL 1.0（StarkBuilderSetting 里 isWebGL2 = 0），
/// 而 WebGL 1.0 不支持 Linear 颜色空间，构建前仍为 Linear 就会报
/// "Incompatible color space with graphics API"。
/// 这里在编辑器加载后自动纠正一次，也可以在菜单里手动执行。
/// </summary>
[InitializeOnLoad]
public static class BuildColorSpaceFixer
{
    private const string MenuPath = "Tools/修复 WebGL 颜色空间为 Gamma";

    private static int _retry;

    static BuildColorSpaceFixer()
    {
        // 延后执行，避免在脚本重载/资源导入过程中改动 PlayerSettings
        EditorApplication.delayCall += TryApply;
    }

    private static void TryApply()
    {
        if (PlayerSettings.colorSpace == ColorSpace.Gamma)
            return;

        // 编辑器正在编译或导入资源时先排队，避免和导入流程打架
        if (EditorApplication.isCompiling || EditorApplication.isUpdating)
        {
            if (_retry++ < 200)
                EditorApplication.delayCall += TryApply;
            return;
        }

        Apply();
    }

    [MenuItem(MenuPath)]
    public static void Apply()
    {
        if (PlayerSettings.colorSpace == ColorSpace.Gamma)
        {
            Debug.Log("[构建] Color Space 已经是 Gamma，无需修改。");
            return;
        }

        PlayerSettings.colorSpace = ColorSpace.Gamma;
        AssetDatabase.SaveAssets();

        Debug.LogWarning("[构建] Color Space 原本是 Linear，已切换为 Gamma —— WebGL 1.0 不支持 Linear，" +
                         "抖音小游戏构建必须用 Gamma。Unity 会重新导入纹理，等导入结束再点构建。");
    }
}
