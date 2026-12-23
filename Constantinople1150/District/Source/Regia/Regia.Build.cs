using UnrealBuildTool;
public class Regia : ModuleRules
{
    public Regia(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","Json","RHI","RenderCore","PhysicsCore"});
        PrivateDependencyModuleNames.AddRange(new string[]{"EngineSettings","HairStrandsCore","ProceduralMeshComponent","SlateCore","ImageCore"});
        PrivateDefinitions.Add("REGIA_YARD_FONTS=1");
        foreach(string Face in new string[]{"SourceSans3","CormorantGaramond"})
        {
            string Folder = "$(ProjectDir)/Art/Reference/Fonts/" + Face + "/";
            RuntimeDependencies.Add(Folder + Face + "[wght].ttf", StagedFileType.UFS);
            RuntimeDependencies.Add(Folder + "OFL.txt", StagedFileType.UFS);
        }
        // Iron's alternate headings travel with their licence, like the
        // plates. The original guide and its packaged fonts stay intact.
        string IronType = "$(ProjectDir)/Art/Reference/Fonts/SourceSerif4/";
        RuntimeDependencies.Add(IronType + "SourceSerif4[opsz,wght].ttf", StagedFileType.NonUFS);
        RuntimeDependencies.Add(IronType + "OFL.txt", StagedFileType.NonUFS);
        // Ship the optional Wardrobe face and its licence with the loose
        // interface art. Reading the same file also works in the editor.
        string StudyFont = "$(ProjectDir)/Art/Reference/Fonts/Commissioner/";
        RuntimeDependencies.Add(StudyFont + "Commissioner[FLAR,VOLM,slnt,wght].ttf", StagedFileType.NonUFS);
        RuntimeDependencies.Add(StudyFont + "OFL.txt", StagedFileType.NonUFS);
        // Keep illustrations independent of level packages. The same
        // lossless inputs are available in the editor and staged builds.
        foreach(string Page in new string[]{"Marmara","Guard","Catacomb","Bell","Knot","Names","Trades","Steel","Bows","Crests","Coats","Strides","Seals","Invocations","Stores","Mastery","Zephyr","Mysteries","Satchel","Ways","Quarry","Triumph"})
            RuntimeDependencies.Add("$(ProjectDir)/Art/Folio/" + Page + ".png", StagedFileType.NonUFS);
        if(Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new string[]{"MeshDescription","StaticMeshDescription","AssetRegistry","UnrealEd",
                "SkeletalMeshUtilitiesCommon","SkeletalMeshDescription","AnimationCore"});
        }
    }
}
