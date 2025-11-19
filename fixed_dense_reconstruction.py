def run_dense_reconstruction_cpu_alternative(self):
    """Stage 4: Dense Reconstruction using CPU-friendly methods"""
    
    # Method 1: Try OpenMVS conversion
    try:
        return self._try_openmvs_reconstruction()
    except Exception as e:
        print(f"OpenMVS method failed: {e}")
        
    # Method 2: Fallback to COLMAP CPU with very light settings
    print("Falling back to COLMAP CPU with minimal settings...")
    return self._try_colmap_cpu_minimal()

def _try_openmvs_reconstruction(self):
    """Try OpenMVS-based reconstruction"""
    print("Attempting OpenMVS conversion...")
    
    mvs_path = os.path.join(self.project_path, "mvs")
    os.makedirs(mvs_path, exist_ok=True)
    
    # Fix 1: Check available output types first
    cmd_check = ["colmap", "model_converter", "--help"]
    result = subprocess.run(cmd_check, capture_output=True, text=True)
    
    if "MVS" not in result.stdout and "mvs" not in result.stdout:
        print("MVS output type not supported in this COLMAP version")
        raise Exception("MVS not supported")
    
    # Fix 2: Use correct output format
    model_output = os.path.join(mvs_path, "model")
    cmd_convert = [
        "colmap", "model_converter",
        "--input_path", os.path.join(self.sparse_path, "0"),
        "--output_path", model_output,
        "--output_type", "TXT"  # Export as TXT first
    ]
    
    if not self._run_command("Stage 4a: Converting to TXT", cmd_convert):
        raise Exception("TXT conversion failed")
    
    # Fix 3: Alternative - use colmap2mvs script if available
    # Check if we have cameras.txt, images.txt, points3D.txt
    cameras_file = os.path.join(model_output, "cameras.txt")
    if not os.path.exists(cameras_file):
        raise Exception("TXT export failed - cameras.txt not found")
    
    print("COLMAP TXT export successful, but OpenMVS integration needs manual setup")
    print(f"Exported files to: {model_output}")
    return False  # For now, don't proceed with OpenMVS

def _try_colmap_cpu_minimal(self):
    """Ultra-light COLMAP CPU reconstruction"""
    print("Using minimal COLMAP CPU settings...")
    
    # Image undistortion with reduced settings
    cmd_undistort = [
        "colmap", "image_undistorter", 
        "--image_path", self.image_path, 
        "--input_path", os.path.join(self.sparse_path, "0"), 
        "--output_path", self.dense_path, 
        "--output_type", "COLMAP",
        "--max_image_size", "800"  # Very small for CPU
    ]
    if not self._run_command("Stage 4a: Image Undistortion (Minimal)", cmd_undistort):
        return False

    # Minimal dense matching
    cmd_stereo = [
        "colmap", "patch_match_stereo",
        "--workspace_path", self.dense_path,
        "--PatchMatchStereo.max_image_size", "400",     # Very small
        "--PatchMatchStereo.window_radius", "2",        # Minimal window  
        "--PatchMatchStereo.num_samples", "5",          # Very few samples
        "--PatchMatchStereo.num_iterations", "2",       # Minimal iterations
        "--PatchMatchStereo.geom_consistency", "false", # Disable for speed
        "--PatchMatchStereo.cache_size", "8"            # Tiny cache
    ]
    
    if not self._run_command("Stage 4b: Minimal Dense Matching", cmd_stereo):
        print("Even minimal settings failed. Your CPU may be too limited for dense reconstruction.")
        return False
    
    # Stereo fusion
    cmd_fusion = [
        "colmap", "stereo_fusion", 
        "--workspace_path", self.dense_path, 
        "--output_path", os.path.join(self.dense_path, "fused.ply"),
        "--StereoFusion.max_image_size", "400"  # Consistent with above
    ]
    
    if not self._run_command("Stage 4c: Stereo Fusion", cmd_fusion):
        return False
    
    return True

# Alternative: Skip dense reconstruction entirely
def run_sparse_only_reconstruction(self):
    """Skip dense reconstruction, export sparse point cloud only"""
    print("Skipping dense reconstruction, exporting sparse point cloud...")
    
    # Export sparse point cloud
    sparse_ply = os.path.join(self.project_path, "sparse_points.ply")
    cmd_export = [
        "colmap", "model_converter",
        "--input_path", os.path.join(self.sparse_path, "0"),
        "--output_path", sparse_ply,
        "--output_type", "PLY"
    ]
    
    if self._run_command("Sparse Point Cloud Export", cmd_export):
        print(f"Sparse point cloud saved to: {sparse_ply}")
        return True
    
    return False