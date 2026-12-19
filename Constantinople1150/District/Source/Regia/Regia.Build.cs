using UnrealBuildTool;
public class Regia : ModuleRules
{
    public Regia(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","Json","RHI","RenderCore","PhysicsCore"});
        PrivateDependencyModuleNames.AddRange(new string[]{"HairStrandsCore","ProceduralMeshComponent"});
        if(Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new string[]{"MeshDescription","StaticMeshDescription","AssetRegistry","UnrealEd",
                "SkeletalMeshUtilitiesCommon","SkeletalMeshDescription","AnimationCore"});
        }
    }
}
