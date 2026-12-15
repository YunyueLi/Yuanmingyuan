def tune(s,shot,mode):
 c=s.cycles
 dense=shot in (1,2,3,4,5,8,10,11,15,16,17,18,19,20,21,22)
 c.samples=128 if shot in (1,8,10,11,16,17,19) or mode=='print' else 96 if dense else 64
 c.use_adaptive_sampling=True
 c.adaptive_threshold=.012 if dense else .015
 c.adaptive_min_samples=32 if dense else 24
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE'
 c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_quality='HIGH'
 c.denoising_use_gpu=False;c.use_light_tree=True
 c.sample_clamp_direct=10.;c.sample_clamp_indirect=2.5
 c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.65
 c.use_animated_seed=False;c.seed=837
 for layer in s.view_layers:
    layer.samples=0;layer.use_pass_normal=True;layer.use_pass_diffuse_color=True
    layer.cycles.use_denoising=True;layer.cycles.denoising_store_passes=False
 print('GUIDES', c.device,c.samples,c.adaptive_min_samples,c.adaptive_threshold,c.denoiser,c.denoising_prefilter,c.denoising_input_passes,c.denoising_quality,c.use_light_tree,c.pixel_filter_type,c.filter_width,c.sample_clamp_direct,c.sample_clamp_indirect,c.use_animated_seed,flush=True)

def edition(s,clip,cpu=False):
    c=s.cycles
    dense=clip in (1,6,7,10,11,12)
    c.samples=64 if dense else 48
    c.adaptive_min_samples=24 if dense else 20
    c.adaptive_threshold=.015 if dense else .018
    c.denoising_use_gpu=not cpu
    assert c.use_light_tree and c.denoising_prefilter=='ACCURATE' and c.denoising_input_passes=='RGB_ALBEDO_NORMAL' and c.denoiser=='OPENIMAGEDENOISE' and not c.use_animated_seed
    print('EDITION',clip,c.samples,c.adaptive_min_samples,c.adaptive_threshold,'OIDN_GPU',c.denoising_use_gpu,flush=True)
