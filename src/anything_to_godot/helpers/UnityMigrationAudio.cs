using System;
using System.Globalization;
using System.IO;
using System.Security.Cryptography;
using UnityEditor;
using UnityEngine;

public static class UnityMigrationAudio
{
    static string Hash(string path)
    {
        using (var sha = SHA256.Create())
        using (var file = File.OpenRead(path))
            return BitConverter.ToString(sha.ComputeHash(file)).Replace("-", "").ToLowerInvariant();
    }

    public static void ExportAsset(string asset, UnityMigrationContext.Report report, UnityMigrationContext.Request request)
    {
        if (AssetDatabase.GetMainAssetTypeAtPath(asset) != typeof(AudioClip)) return;
        foreach (var existing in report.audio_clips) if (existing.asset == asset) return;
        var record = new UnityMigrationContext.AudioClipRecord { asset = asset,
            build_target = EditorUserBuildSettings.activeBuildTarget.ToString(),
            platform = BuildPipeline.GetBuildTargetGroup(EditorUserBuildSettings.activeBuildTarget).ToString() };
        report.audio_clips.Add(record);
        if (!File.Exists(asset)) { record.reason = "Source asset is not a directly readable project file."; return; }
        record.source_sha256 = Hash(asset);
        var importer = AssetImporter.GetAtPath(asset) as AudioImporter;
        if (importer == null) { record.reason = "Main AudioClip has no AudioImporter."; return; }
        record.platform_override = importer.ContainsSampleSettingsOverride(record.platform);
        var settings = record.platform_override ? importer.GetOverrideSampleSettings(record.platform) : importer.defaultSampleSettings;
        record.compression = settings.compressionFormat.ToString(); record.load_type = settings.loadType.ToString();
        record.sample_rate_setting = settings.sampleRateSetting.ToString(); record.quality = settings.quality;
        if (settings.loadType != AudioClipLoadType.DecompressOnLoad)
        { record.reason = "GetData requires DecompressOnLoad; importer unchanged."; return; }
        var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(asset);
        record.frames = clip.samples; record.channels = clip.channels; record.sample_rate = clip.frequency;
        long count = (long)clip.samples * clip.channels;
        if (count < 1 || count > 16000000 || clip.frequency < 1 || clip.channels < 1)
        { record.reason = "Invalid clip dimensions or more than 16000000 interleaved samples."; return; }
        if (!clip.LoadAudioData() || clip.loadState != AudioDataLoadState.Loaded)
        { record.reason = "Clip did not load synchronously; importer unchanged."; return; }
        var samples = new float[(int)count];
        if (!clip.GetData(samples, 0)) { record.reason = "GetData returned false."; return; }
        foreach (var sample in samples)
            if (float.IsNaN(sample) || float.IsInfinity(sample)) { record.reason = "Nonfinite decoded sample."; return; }
        string guid; long localId;
        if (!AssetDatabase.TryGetGUIDAndLocalFileIdentifier(clip, out guid, out localId))
        { record.reason = "AudioClip identity unavailable."; return; }
        record.guid = guid; record.local_id = localId.ToString(CultureInfo.InvariantCulture);
        record.file = "audio/" + guid + "-" + record.local_id + ".f32";
        var path = Path.Combine(Path.GetDirectoryName(request.output), record.file);
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        using (var writer = new BinaryWriter(File.Open(path, FileMode.CreateNew)))
            foreach (var sample in samples) writer.Write(sample);
        record.sha256 = Hash(path); record.status = "exported";
    }
}
