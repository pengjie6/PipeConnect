using UnityEngine;

namespace MainMenu
{
    /// <summary>
    /// 在运行时把 sideArea 预制体实例化到当前节点（MainMenuPanel）下面。
    /// 挂在 MainMenuPanel 上，把 sideArea.prefab 拖到 sideAreaPrefab 字段即可。
    /// </summary>
    public class SideAreaSpawner : MonoBehaviour
    {
        [Tooltip("要生成的 sideArea 预制体")]
        [SerializeField] private GameObject sideAreaPrefab;

        [Tooltip("Awake 时自动生成")]
        [SerializeField] private bool spawnOnAwake = true;

        private GameObject spawned;

        public GameObject Spawned
        {
            get { return spawned; }
        }

        private void Awake()
        {
            if (spawnOnAwake)
            {
                Spawn();
            }
        }

        public GameObject Spawn()
        {
            if (spawned != null)
            {
                return spawned;
            }

            if (sideAreaPrefab == null)
            {
                Debug.LogWarning("[SideAreaSpawner] sideAreaPrefab 未赋值，跳过生成。", this);
                return null;
            }

            spawned = Instantiate(sideAreaPrefab, transform, false);
            spawned.name = sideAreaPrefab.name;
            spawned.transform.SetAsLastSibling();
            return spawned;
        }
    }
}
