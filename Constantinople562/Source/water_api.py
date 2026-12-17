import unreal as u
def log(k,v):u.log("Ripple "+k+" | "+str(v))
for k in ['TranslucencyLightingMode','RefractionMode','RefractionMethod','MaterialShadingModel','BlendMode','MaterialExpressionSingleLayerWaterMaterialOutput','MaterialExpressionThinTranslucentMaterialOutput','LevelEditorSubsystem','MaterialExpressionSceneColor','MaterialExpressionReflectionVectorWS','MaterialExpressionFresnel','MaterialExpressionCameraVectorWS','MaterialExpressionVertexNormalWS','MaterialExpressionNoise']:
    v=getattr(u,k,None)
    log(k,[q for q in dir(v) if not q.startswith('_') and (q.isupper() or 'save' in q)] if v else 'absent')
for line in u.Material.__doc__.splitlines():
    if any(x in line for x in ['transluc','refract','shading_model','blend_mode','screen_space','velocity','normal_curvature','distort','opacity','material_domain','output_translucent']):log('prop',line[:175])
for k in ['MaterialExpressionSingleLayerWaterMaterialOutput','MaterialExpressionSceneColor','MaterialExpressionFresnel','MaterialExpressionReflectionVectorWS']:
    if hasattr(u,k):log(k+'desc',getattr(u,k).__doc__[:900])
log('save as',u.LevelEditorSubsystem.save_current_level.__doc__)
