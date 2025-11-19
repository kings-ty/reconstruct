#!/usr/bin/env python3

import cv2
import os
import sys
import argparse
from pathlib import Path

def extract_frames(video_path, num_frames=10, output_dir=None):
    """
    Extract frames from video file
    
    Args:
        video_path (str): Path to video file
        num_frames (int): Number of frames to extract
        output_dir (str): Output directory for frames (default: same as video)
    """
    
    # Check if video file exists
    if not os.path.exists(video_path):
        print(f"Error: Video file '{video_path}' not found!")
        return False
    
    # Create output directory
    if output_dir is None:
        video_dir = os.path.dirname(video_path)
        video_name = Path(video_path).stem
        output_dir = os.path.join(video_dir, f"{video_name}_frames")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video file '{video_path}'")
        return False
    
    # Get video properties
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"Video info:")
    print(f"  - Total frames: {total_frames}")
    print(f"  - FPS: {fps:.2f}")
    print(f"  - Duration: {duration:.2f} seconds")
    print(f"  - Extracting {num_frames} frames...")
    
    # Calculate frame interval
    if num_frames >= total_frames:
        frame_interval = 1
        num_frames = total_frames
        print(f"Warning: Requested more frames than available. Extracting all {total_frames} frames.")
    else:
        frame_interval = total_frames // num_frames
    
    extracted_count = 0
    current_frame = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        # Extract frame at specified intervals
        if current_frame % frame_interval == 0 and extracted_count < num_frames:
            # Create filename with frame number and timestamp
            timestamp = current_frame / fps if fps > 0 else current_frame
            filename = f"frame_{extracted_count:04d}_t{timestamp:.2f}s_{num_frames}frames.jpg"
            filepath = os.path.join(output_dir, filename)
            
            # Save frame
            cv2.imwrite(filepath, frame)
            print(f"  [{extracted_count+1}/{num_frames}] Saved: {filename}")
            
            extracted_count += 1
        
        current_frame += 1
    
    cap.release()
    
    print(f"\nExtraction complete!")
    print(f"Saved {extracted_count} frames to: {output_dir}")
    
    return True

def main():
    parser = argparse.ArgumentParser(description="Extract frames from video file")
    parser.add_argument("video_path", help="Path to video file")
    parser.add_argument("-n", "--frames", type=int, default=10, 
                       help="Number of frames to extract (default: 10)")
    parser.add_argument("-o", "--output", help="Output directory (default: video_name_frames)")
    
    args = parser.parse_args()
    
    # Extract frames
    success = extract_frames(args.video_path, args.frames, args.output)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()