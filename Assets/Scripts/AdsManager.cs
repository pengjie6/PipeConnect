using System;
using Game;
using UnityEngine;

/// <summary>
/// 游戏侧广告门面（Facade）。
/// 所有广告统一走抖音小游戏：本类 -> AdSDK/AdManager -> TikTokPlatform -> TTSDK。
/// 原来的 AdMob / Unity Ads 分支已全部移除。
/// </summary>
// ReSharper disable once HollowTypeName
public partial class AdsManager : Singleton<AdsManager>
{
    public bool Initialized { get; private set; }

    public static int InterstitialCount { get; private set; } = 0;

    public static bool HaveSetupConsent => PrefManager.HasKey(nameof(ConsentActive));

    public static bool ConsentActive
    {
        get => PrefManager.GetBool(nameof(ConsentActive));
        set => PrefManager.SetBool(nameof(ConsentActive), value);
    }

    /// <summary>
    /// 抖音广告平台是否就绪（Splash 场景里的 AdManager 负责真正的初始化）。
    /// </summary>
    private static bool PlatformReady => AdManager.Instance != null;

    void Start()
    {
        // 隐私声明弹窗已停用，初始化不再依赖 Consent 状态
        Init();
    }

    public void Init()
    {
        if (Initialized)
            return;

        Initialized = true;

        if (!PlatformReady)
        {
            Debug.LogWarning("[广告] 场景中没有 AdManager，抖音广告不可用");
        }
        else
        {
            Debug.Log("[广告] 已接入抖音小游戏广告（AdManager 就绪）");
        }
    }

    public enum VideoType
    {
        Skip,
        Full
    }
}

// ReSharper disable once HollowTypeName
public partial class AdsManager
{
    /// <summary>
    /// 插屏广告：抖音插屏实例由 TikTokPlatform 内部维护（15s 首次限制、30s 间隔也在里面）。
    /// </summary>
    public static void ShowInterstitial()
    {
        if (Application.isEditor)
        {
            Debug.Log("[广告][编辑器模拟] 插屏广告");
            return;
        }

        var manager = AdManager.Instance;
        if (manager != null)
        {
            manager.ShowInterstitialAd();
        }
    }

    /// <summary>
    /// 播放视频广告。
    /// rewarded = true 走激励视频（看完才回调 true）；false 走插屏（无奖励语义，直接回调 true）。
    /// </summary>
    // ReSharper disable once FlagArgument
    public static void ShowVideoAds(bool rewarded, Action<bool> completed = null)
    {
        if (!rewarded)
        {
            ShowInterstitial();
            completed?.Invoke(true);
            return;
        }

        // 编辑器 / 非移动平台下 TTSDK 是 mock，直接放行，方便调试流程
        if (Application.isEditor)
        {
            Debug.Log("[广告][编辑器模拟] 激励视频播放成功");
            completed?.Invoke(true);
            return;
        }

        if (!PlatformReady)
        {
            Debug.LogWarning("[广告] AdManager 不存在，无法播放激励视频");
            completed?.Invoke(false);
            return;
        }

        AdManager.Instance.ShowRewardedVideoAd(
            () => completed?.Invoke(true),
            error =>
            {
                Debug.LogWarning($"[广告] 激励视频播放失败：{error}");
                completed?.Invoke(false);
            });    }

    public static bool IsVideoAvailable(bool rewarded = true)
    {
        if (Application.isEditor)
            return true;

        return PlatformReady;
    }

    public static bool IsInterstitialAvailable()
    {
        if (Application.isEditor)
            return true;

        return PlatformReady;
    }
}


public partial class AdsManager
{
    private static int AdsPassLeftCount
    {
        get
        {
            if (!PlayerPrefs.HasKey(nameof(AdsPassLeftCount)))
            {
                SetForNextAds();
            }

            return PlayerPrefs.GetInt(nameof(AdsPassLeftCount));
        }
        set => PlayerPrefs.SetInt(nameof(AdsPassLeftCount), value);
    }


    public static void ShowOrPassAdsIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;

        if (AdsPassLeftCount <= 0)
        {
            ShowAdsIfPassedIfCan();
        }
        else
        {
            PassAdsIfCan();
        }
    }

    public static void ShowAdsIfPassedIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;
        if (AdsPassLeftCount <= 0)
        {
            ShowInterstitial();
            SetForNextAds();
        }
    }

    private static void SetForNextAds()
    {
        AdsPassLeftCount =
            UnityEngine.Random.Range(GameSettings.Default.AdsSettings.minAndMaxGameOversBetweenInterstitialAds.x,
                GameSettings.Default.AdsSettings.minAndMaxGameOversBetweenInterstitialAds.y + 1);
    }

    public static void PassAdsIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;

        AdsPassLeftCount = Mathf.Max(AdsPassLeftCount - 1, 0);
    }
}
