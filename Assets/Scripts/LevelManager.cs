// /*
// Created by Darsan
// */

using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Game;
using MyGame;
using UnityEngine;

public class LevelManager : MonoBehaviour
{
    /// <summary>每关免费撤销次数</summary>
    public const int DefaultUndoCount = 3;

    /// <summary>看完激励视频补发的撤销次数</summary>
    public const int AdUndoReward = 3;

    public static event Action<int> UndoLeftChanged;

    /// <summary>看完激励视频补发撤销次数后触发，参数为补发的次数</summary>
    public static event Action<int> UndoRewarded;

    public static LevelManager Instance { get; private set; }
    public static event Action LevelCompleted;

    [SerializeField] private AudioClip _winClip;
    [SerializeField] private Board _board;

    public LevelGroup LevelGroup { get; private set; }
    public Level Level { get; private set; }

    /// <summary>本关剩余撤销次数，为 0 时点撤销会走激励视频</summary>
    public int UndoLeft { get; private set; }

    


    public State CurrentState { get; private set; } = State.None;
    public bool HasUndo => _board.HasUndo;

    private void Awake()
    {
        Instance = this;
        var loadGameData = GameManager.LoadGameData;
        LevelGroup = loadGameData.LevelGroup;
        Level = loadGameData.Level;
        LoadLevel();
        CurrentState = State.Playing;
        UndoLeft = DefaultUndoCount + MenuWatchAdButton.ConsumePendingUndo();
        _board.Completed += OverTheGame;
    }

    private void LoadLevel()
    {
       _board.SetUp(Level.grid,Level.paths);
    }

    public void OnClickUndo()
    {
        if(CurrentState!=State.Playing )
            return;

        if (!_board.HasUndo)
            return;

        if (UndoLeft > 0)
        {
            UndoLeft--;
            _board.Undo();
            UndoLeftChanged?.Invoke(UndoLeft);
            return;
        }

        // 免费次数用完：看一段激励视频，补 3 次撤销
        AdConfirm.Show(() =>
        {
            UndoLeft += AdUndoReward;
            UndoLeftChanged?.Invoke(UndoLeft);
            UndoRewarded?.Invoke(AdUndoReward);
        });
    }

    private void Update()
    {

        if(CurrentState != State.Playing)
            return;

      
    }




    private void OverTheGame()
    {
        if(CurrentState!=State.Playing)
            return;

        PlayClipIfCan(_winClip);
        CurrentState = State.Over;
      
        ResourceManager.CompleteLevel(LevelGroup.id,Level.no);
        LevelCompleted?.Invoke();
    }

    private void PlayClipIfCan(AudioClip clip,float volume=0.35f)
    {
        if(!AudioManager.IsSoundEnable || clip ==null)
            return;
        AudioSource.PlayClipAtPoint(clip,Camera.main.transform.position,volume);
    }



    public enum State
    {
        None,Playing,Over
    }

}

[Serializable]
public class LevelGroup:IEnumerable<Level>
{
    public string id;
    public string name;

    public List<Level> levels;

    public IEnumerator<Level> GetEnumerator()
    {
        return levels?.GetEnumerator() ?? Enumerable.Empty<Level>().GetEnumerator();
    }

    IEnumerator IEnumerable.GetEnumerator()
    {
        return GetEnumerator();
    }
}


[Serializable]
public struct Level
{
    public int no;
    public int grid;
    public List<PathData> paths;
}

[Serializable]
public struct PathData : IEnumerable<Vector2Int>
{
    public List<Vector2Int> points;
    public int color;


    public IEnumerator<Vector2Int> GetEnumerator()
    {
        return points.GetEnumerator();
    }

    IEnumerator IEnumerable.GetEnumerator()
    {
        return GetEnumerator();
    }
}