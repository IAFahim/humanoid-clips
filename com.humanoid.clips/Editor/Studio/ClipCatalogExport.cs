using Studio.Authoring;

namespace HumanoidClips.Editor
{
    public sealed class ClipCatalogExport : IJsonExport
    {
        public string Id => "com.humanoid.clips";
        public string DisplayName => "Humanoid Clips catalog";
        public bool CanExport => ClipCatalog.CanExport;
        public void Write(string directory) => ClipCatalog.Write(directory);
    }
}
