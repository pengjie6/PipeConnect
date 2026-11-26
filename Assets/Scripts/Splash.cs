// /*
// Created by Darsan
// */

using MyGame;
using UnityEngine;

public class Splash : MonoBehaviour
{
    private void Start()
    {
        // 隐私声明弹窗已停用，直接进主菜单
        GameManager.LoadScene("MainMenu");
    }
}
