// /*
// Created by Darsan
// */

using System.Collections;
using Game;
using MyGame;
using UnityEngine;
using UnityEngine.UI;

public class GamePlayPanel : ShowHidable
{
    [SerializeField] private Button _undoBtn;
    [SerializeField] private Text _lvlTxt;
    [SerializeField] private Text _undoLeftTxt;
    [SerializeField] private Text _rewardTipTxt;

    private Coroutine _tipRoutine;
    private Vector2 _tipBasePos;
    private Color _tipBaseColor;
    private bool _tipInited;

    private void Start()
    {
        _lvlTxt.text = $"第 {LevelManager.Instance.Level.no} 关";
        LevelManager.UndoLeftChanged += OnUndoLeftChanged;
        LevelManager.UndoRewarded += OnUndoRewarded;
        RefreshUndoLeft();

        if (_rewardTipTxt != null)
        {
            _tipBasePos = _rewardTipTxt.rectTransform.anchoredPosition;
            _tipBaseColor = _rewardTipTxt.color;
            _tipInited = true;
            _rewardTipTxt.gameObject.SetActive(false);
        }
    }

    protected override void OnDisable()
    {
        base.OnDisable();

        // 面板被隐藏时协程会中断，这里把提示复位，避免下次显示时留下半透明残影
        ResetRewardTip();
    }

    private void OnDestroy()
    {
        LevelManager.UndoLeftChanged -= OnUndoLeftChanged;
        LevelManager.UndoRewarded -= OnUndoRewarded;
    }

    public void OnClickUndo()
    {
        LevelManager.Instance.OnClickUndo();
    }

    public void OnClickRestart()
    {
        GameManager.LoadGame(new LoadGameData
        {
            Level = LevelManager.Instance.Level,
            LevelGroup = LevelManager.Instance.LevelGroup,
        },false);
    }

    public void OnClickSkip()
    {
        if (!AdsManager.IsVideoAvailable())
        {
            SharedUIManager.PopUpPanel.ShowAsInfo("网络不可用","抱歉，暂时没有可用的视频广告，请检查网络连接后重试。");
            return;
        }

        SharedUIManager.PopUpPanel.ShowAsConfirmation("跳过本关","观看一段视频即可跳过本关", success =>
        {
            if(!success)
                return;

            AdsManager.ShowVideoAds(true, s =>
            {
                if(!s)
                    return;
//                ResourceManager.CompleteLevel(LevelManager.Instance.GameMode, LevelManager.Instance.Level.no);
                UIManager.Instance.LoadNextLevel();
            });
          
        });
    }

    public void OnClickMenu()
    {
        // 打开菜单/设置时穿插一次插屏；抖音插屏内部有 15s 首屏限制和 30s 间隔，重复请求会被忽略
        AdsManager.ShowInterstitial();

        SharedUIManager.PopUpPanel.ShowAsConfirmation("退出游戏？","确定要退出当前关卡吗？", success =>
        {
            if(!success)
                return;

            GameManager.LoadScene("MainMenu");
        });
    }

    private void Update()
    {
        _undoBtn.interactable = LevelManager.Instance.HasUndo;
    }

    private void OnUndoLeftChanged(int left)
    {
        RefreshUndoLeft();
    }

    private void RefreshUndoLeft()
    {
        if (_undoLeftTxt == null)
            return;

        var manager = LevelManager.Instance;
        var left = manager != null ? manager.UndoLeft : 0;
        _undoLeftTxt.text = left > 0 ? left.ToString() : "广告";
    }

    private void OnUndoRewarded(int amount)
    {
        ShowRewardTip($"撤销次数 +{amount}");
    }

    /// <summary>在屏幕中央弹出一行提示，淡入后停留片刻再淡出（不阻塞操作）</summary>
    private void ShowRewardTip(string message)
    {
        if (!_tipInited)
            return;

        if (_tipRoutine != null)
        {
            StopCoroutine(_tipRoutine);
            _tipRoutine = null;
        }

        _tipRoutine = StartCoroutine(RewardTipRoutine(message));
    }

    private void ResetRewardTip()
    {
        if (!_tipInited)
            return;

        _tipRoutine = null;
        _rewardTipTxt.color = _tipBaseColor;
        _rewardTipTxt.rectTransform.anchoredPosition = _tipBasePos;
        _rewardTipTxt.gameObject.SetActive(false);
    }

    private IEnumerator RewardTipRoutine(string message)
    {
        var tip = _rewardTipTxt;
        tip.text = message;

        var rt = tip.rectTransform;
        var basePos = _tipBasePos;
        var color = _tipBaseColor;
        color.a = 0f;
        tip.color = color;
        rt.anchoredPosition = basePos;
        tip.gameObject.SetActive(true);

        const float fadeIn = 0.15f;
        const float hold = 1.1f;
        const float fadeOut = 0.35f;
        const float rise = 60f;

        // 淡入 + 轻微上浮
        for (var t = 0f; t < fadeIn; t += Time.deltaTime)
        {
            var k = Mathf.Clamp01(t / fadeIn);
            color.a = k;
            tip.color = color;
            rt.anchoredPosition = basePos + Vector2.up * (rise * k);
            yield return null;
        }

        color.a = 1f;
        tip.color = color;

        yield return new WaitForSeconds(hold);

        // 淡出
        for (var t = 0f; t < fadeOut; t += Time.deltaTime)
        {
            var k = Mathf.Clamp01(t / fadeOut);
            color.a = 1f - k;
            tip.color = color;
            rt.anchoredPosition = basePos + Vector2.up * (rise * (1f - k * 0.35f));
            yield return null;
        }

        tip.gameObject.SetActive(false);
        tip.color = _tipBaseColor;
        rt.anchoredPosition = _tipBasePos;
        _tipRoutine = null;
    }
}
