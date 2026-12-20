using UnrealBuildTool;
public class Regia : ModuleRules
{
    public Regia(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","Json","RHI","RenderCore","PhysicsCore"});
        PrivateDependencyModuleNames.AddRange(new string[]{"HairStrandsCore","ProceduralMeshComponent","SlateCore"});
        PrivateDefinitions.Add("REGIA_YARD_FONTS=1");
        foreach(string Face in new string[]{"SourceSans3","CormorantGaramond"})
        {
            string Folder = "$(ProjectDir)/Art/Reference/Fonts/" + Face + "/";
            RuntimeDependencies.Add(Folder + Face + "[wght].ttf", StagedFileType.UFS);
            RuntimeDependencies.Add(Folder + "OFL.txt", StagedFileType.UFS);
        }
        if(Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new string[]{"MeshDescription","StaticMeshDescription","AssetRegistry","UnrealEd",
                "SkeletalMeshUtilitiesCommon","SkeletalMeshDescription","AnimationCore"});
        }
    }
}
