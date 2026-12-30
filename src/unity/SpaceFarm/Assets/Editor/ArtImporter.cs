using System.Linq;
using UnityEditor;
using UnityEngine;

namespace SpaceFarm.Editing
{
    /// <summary>Import settings for everything made in Blender and Python.</summary>
    public class ArtImporter : AssetPostprocessor
    {
        static readonly string[] OneShot = { "harvest" };

        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Art/")) return;
            var m = (ModelImporter)assetImporter;
            bool character = assetPath.Contains("/Characters/");
            m.materialImportMode = ModelImporterMaterialImportMode.None;
            m.importCameras = m.importLights = m.importBlendShapes = false;
            m.importAnimation = character;
            m.animationType = character ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            if (character) m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            m.animationCompression = ModelImporterAnimationCompression.KeyframeReduction;
            m.animationPositionError = m.animationRotationError = .1f;
            m.animationScaleError = .1f;
            m.importNormals = ModelImporterNormals.Import;
            m.importTangents = ModelImporterTangents.None;
        }

        void OnPreprocessAnimation()
        {
            if (!assetPath.Contains("/Characters/")) return;
            var m = (ModelImporter)assetImporter;
            m.clipAnimations = m.defaultClipAnimations.Select(c =>
            {
                c.name = c.takeName.Split('_').Last();
                c.loopTime = !OneShot.Contains(c.name);
                return c;
            }).ToArray();
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Art/UI/")) return;
            var t = (TextureImporter)assetImporter;
            string name = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            bool world = name.StartsWith("p_") || name.StartsWith("bubble_") || name.StartsWith("app_icon");
            t.textureType = world ? TextureImporterType.Default : TextureImporterType.Sprite;
            t.alphaIsTransparency = true;
            t.mipmapEnabled = true;
            t.wrapMode = TextureWrapMode.Clamp;
            t.maxTextureSize = 512;
            t.textureCompression = TextureImporterCompression.CompressedHQ;
            if (name.StartsWith("app_icon"))
            {
                t.maxTextureSize = 1024;
                t.textureCompression = TextureImporterCompression.Uncompressed;
            }
            if (!world) t.spriteImportMode = SpriteImportMode.Single;
            if (name == "panel") t.spriteBorder = new Vector4(40, 40, 40, 40);
        }

        void OnPreprocessAudio()
        {
            var a = (AudioImporter)assetImporter;
            a.forceToMono = true;
            var s = a.defaultSampleSettings;
            s.compressionFormat = AudioCompressionFormat.Vorbis;
            s.quality = .6f;
            s.loadType = assetPath.Contains("music") ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
            a.defaultSampleSettings = s;
        }
    }
}
