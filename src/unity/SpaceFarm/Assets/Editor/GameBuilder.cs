using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace SpaceFarm.Editing
{
    /// <summary>Makes the Android file, the Windows version and the self-playing test version.</summary>
    public static class GameBuilder
    {
        const string Version = "0.1.1";

        [MenuItem("Space Farm/Build Android")]
        public static void Android()
        {
            Settings();
            NamedBuildTarget phone = NamedBuildTarget.Android;
            PlayerSettings.SetApplicationIdentifier(phone, "com.spacefarm.game");
            PlayerSettings.SetScriptingBackend(phone, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.bundleVersionCode = 2;
            PlayerSettings.SetAdditionalIl2CppArgs("--jobs=4");       // this PC has 8 GB of memory
            EditorUserBuildSettings.buildAppBundle = false;
            Make(BuildTarget.Android, $"Build/Android/SpaceFarm-{Version}.apk");
        }

        [MenuItem("Space Farm/Build Windows")]
        public static void Windows()
        {
            Settings();
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            Make(BuildTarget.StandaloneWindows64, "Build/Windows/SpaceFarm.exe");
        }

        /// <summary>Same game, but it plays itself, checks the rules and takes pictures.</summary>
        public static void SelfPlay()
        {
            Settings();
            SceneBuilder.Build();
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            Make(BuildTarget.StandaloneWindows64, "Build/SelfPlay/SpaceFarm.exe", "SELFPLAY");
        }

        static void Settings()
        {
            PlayerSettings.productName = "Space Farm";
            PlayerSettings.companyName = "Space Farm";
            PlayerSettings.bundleVersion = Version;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.defaultScreenWidth = 1600;
            PlayerSettings.defaultScreenHeight = 740;
            PlayerSettings.resizableWindow = true;
            Icons();
        }

        static Texture2D Icon(string part) => SceneBuilder.Load<Texture2D>($"Assets/Art/UI/app_icon{part}.png");

        /// <summary>Windows gets a close-up for tiny sizes. Android gets layers, so every phone can cut its own shape, and one plain layer it can colour.</summary>
        static void Icons()
        {
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { Icon("") }, IconKind.Any);
            int[] sizes = PlayerSettings.GetIconSizes(NamedBuildTarget.Standalone, IconKind.Application);
            PlayerSettings.SetIcons(NamedBuildTarget.Standalone, sizes.Select(s => Icon(s <= 48 ? "_small" : "")).ToArray(), IconKind.Application);
#if UNITY_ANDROID
            void Set(PlatformIconKind kind, params Texture2D[] layers)
            {
                PlatformIcon[] icons = PlayerSettings.GetPlatformIcons(NamedBuildTarget.Android, kind);
                foreach (PlatformIcon i in icons) i.SetTextures(layers);
                PlayerSettings.SetPlatformIcons(NamedBuildTarget.Android, kind, icons);
                Debug.Log($"BUILD icons {kind}: {icons.Length} sizes");
            }
            Set(UnityEditor.Android.AndroidPlatformIconKind.Adaptive, Icon("_back"), Icon("_front"), Icon("_mono"));
#endif
        }

        static void Make(BuildTarget target, string path, params string[] defines)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            BuildReport r = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { SceneBuilder.ScenePath },
                target = target,
                targetGroup = BuildPipeline.GetBuildTargetGroup(target),
                locationPathName = path,
                extraScriptingDefines = defines,
            });
            Debug.Log($"BUILD {r.summary.result} {path} {r.summary.totalSize / 1e6:0.0} MB in {r.summary.totalTime.TotalSeconds:0}s");
            foreach (var m in r.steps.SelectMany(s => s.messages).Where(m => m.type == LogType.Error)) Debug.Log("BUILD ERROR " + m.content);
            if (r.summary.result != BuildResult.Succeeded && Application.isBatchMode) EditorApplication.Exit(1);
        }
    }
}
