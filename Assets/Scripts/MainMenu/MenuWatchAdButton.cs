using UnityEngine;

/// <summary>
/// 主菜单（首页）的激励视频按钮：看完广告补 3 次撤销次数，攒着，进关卡后自动带入。
/// </summary>
public class MenuWatchAdButton : MonoBehaviour
{
    /// <summary>主页看一次广告补发的撤销次数</summary>
    public const int RewardUndo = 3;

    private const string PendingUndoKey = "PendingUndoReward";

    public void OnClickWatchAd()
    {
        if (!AdsManager.IsVideoAvailable())
        {
            SharedUIManager.PopUpPanel.ShowAsInfo("网络不可用", "抱歉，暂时没有可用的视频广告，请检查网络连接后重试。");
            return;
        }

        AdConfirm.Show(OnRewarded);
    }

    private static void OnRewarded()
    {
        var total = PrefManager.GetInt(PendingUndoKey) + RewardUndo;
        PrefManager.SetInt(PendingUndoKey, total);

        SharedUIManager.PopUpPanel.ShowAsInfo("恭喜获得", $"撤销次数 +{RewardUndo}\n进入关卡后即可使用");

        Debug.Log($"[广告] 主页激励视频完成，待领取撤销次数 {total} 次");
    }

    /// <summary>取走主页攒下的撤销次数并清空（关卡开始时调用）</summary>
    public static int ConsumePendingUndo()
    {
        var left = PrefManager.GetInt(PendingUndoKey);
        if (left <= 0)
            return 0;

        PrefManager.SetInt(PendingUndoKey, 0);
        return left;
    }
}
