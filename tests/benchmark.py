"""
Performance benchmarks for Hum-to-Music AI.
Tests system performance with various inputs and configurations.
"""

import time
import os
import tempfile
import statistics
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from test_utils import create_test_audio, create_test_melody, cleanup_test_files

try:
    from main import HumToMusicPipeline
    from config import get_config
    IMPORTS_AVAILABLE = True
except ImportError:
    print("Warning: Required modules not available for benchmarks")
    IMPORTS_AVAILABLE = False


class BenchmarkRunner:
    """Run performance benchmarks."""
    
    def __init__(self):
        self.results = {}
        self.test_files = []
        self.test_dirs = []
    
    def cleanup(self):
        """Clean up test files."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except Exception:
                    pass
        
        for dir_path in self.test_dirs:
            if os.path.exists(dir_path):
                try:
                    import shutil
                    shutil.rmtree(dir_path)
                except Exception:
                    pass
        
        cleanup_test_files()
    
    def benchmark_audio_durations(self):
        """Benchmark processing different audio durations."""
        print("📊 Benchmarking different audio durations...")
        
        durations = [1.0, 2.0, 5.0, 10.0]  # seconds
        results = {}
        
        pipeline = HumToMusicPipeline()
        
        for duration in durations:
            print(f"  Testing {duration}s audio...")
            times = []
            
            # Run multiple iterations for average
            for _ in range(3):
                # Create test audio
                test_audio = create_test_audio(frequency=440, duration=duration)
                self.test_files.append(test_audio)
                
                output_dir = tempfile.mkdtemp()
                self.test_dirs.append(output_dir)
                
                # Time the processing
                start_time = time.time()
                
                result = pipeline.process_humming(
                    input_audio_path=test_audio,
                    output_dir=output_dir,
                    use_fluidsynth=False
                )
                
                end_time = time.time()
                
                if result.get("success", False):
                    times.append(end_time - start_time)
            
            if times:
                avg_time = statistics.mean(times)
                results[duration] = {
                    "avg_time": avg_time,
                    "min_time": min(times),
                    "max_time": max(times),
                    "real_time_ratio": avg_time / duration
                }
                
                print(f"    Average: {avg_time:.2f}s (ratio: {avg_time/duration:.2f}x)")
        
        self.results["audio_durations"] = results
        return results
    
    def benchmark_quality_settings(self):
        """Benchmark different quality settings."""
        print("📊 Benchmarking quality settings...")
        
        qualities = ["fast", "balanced"]  # Skip high_quality for speed
        results = {}
        
        # Create test audio
        test_audio = create_test_audio(frequency=440, duration=3.0)
        self.test_files.append(test_audio)
        
        for quality in qualities:
            print(f"  Testing {quality} quality...")
            times = []
            
            config = get_config(quality)
            
            # Run multiple iterations
            for _ in range(3):
                pipeline = HumToMusicPipeline(sample_rate=config["audio"]["sample_rate"])
                
                output_dir = tempfile.mkdtemp()
                self.test_dirs.append(output_dir)
                
                start_time = time.time()
                
                result = pipeline.process_humming(
                    input_audio_path=test_audio,
                    output_dir=output_dir,
                    confidence_threshold=config["audio"]["confidence_threshold"],
                    use_fluidsynth=False
                )
                
                end_time = time.time()
                
                if result.get("success", False):
                    times.append(end_time - start_time)
            
            if times:
                avg_time = statistics.mean(times)
                results[quality] = {
                    "avg_time": avg_time,
                    "min_time": min(times),
                    "max_time": max(times)
                }
                
                print(f"    Average: {avg_time:.2f}s")
        
        self.results["quality_settings"] = results
        return results
    
    def benchmark_melodies_vs_tones(self):
        """Benchmark melody vs single tone processing."""
        print("📊 Benchmarking melodies vs single tones...")
        
        results = {}
        pipeline = HumToMusicPipeline()
        
        # Single tone
        print("  Testing single tone...")
        single_tone_times = []
        
        for _ in range(3):
            test_audio = create_test_audio(frequency=440, duration=2.0)
            self.test_files.append(test_audio)
            
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            start_time = time.time()
            result = pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                use_fluidsynth=False
            )
            end_time = time.time()
            
            if result.get("success", False):
                single_tone_times.append(end_time - start_time)
        
        # Melody
        print("  Testing melody...")
        melody_times = []
        
        for _ in range(3):
            frequencies = [440, 494, 523, 587, 659]  # 5 notes
            test_audio = create_test_melody(frequencies, note_duration=0.4)
            self.test_files.append(test_audio)
            
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            start_time = time.time()
            result = pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                use_fluidsynth=False
            )
            end_time = time.time()
            
            if result.get("success", False):
                melody_times.append(end_time - start_time)
        
        if single_tone_times and melody_times:
            results["single_tone"] = {
                "avg_time": statistics.mean(single_tone_times),
                "min_time": min(single_tone_times),
                "max_time": max(single_tone_times)
            }
            
            results["melody"] = {
                "avg_time": statistics.mean(melody_times),
                "min_time": min(melody_times),
                "max_time": max(melody_times)
            }
            
            print(f"    Single tone average: {results['single_tone']['avg_time']:.2f}s")
            print(f"    Melody average: {results['melody']['avg_time']:.2f}s")
        
        self.results["melodies_vs_tones"] = results
        return results
    
    def benchmark_memory_usage(self):
        """Benchmark memory usage."""
        print("📊 Benchmarking memory usage...")
        
        try:
            import psutil
            process = psutil.Process()
        except ImportError:
            print("  psutil not available, skipping memory benchmarks")
            return {}
        
        results = {}
        pipeline = HumToMusicPipeline()
        
        # Baseline memory
        baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Test with different audio lengths
        durations = [1.0, 5.0, 10.0]
        
        for duration in durations:
            print(f"  Testing memory with {duration}s audio...")
            
            test_audio = create_test_audio(frequency=440, duration=duration)
            self.test_files.append(test_audio)
            
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            # Memory before processing
            before_memory = process.memory_info().rss / 1024 / 1024
            
            result = pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                use_fluidsynth=False
            )
            
            # Memory after processing
            after_memory = process.memory_info().rss / 1024 / 1024
            
            if result.get("success", False):
                memory_increase = after_memory - before_memory
                results[f"{duration}s"] = {
                    "baseline_mb": baseline_memory,
                    "before_mb": before_memory,
                    "after_mb": after_memory,
                    "increase_mb": memory_increase,
                    "increase_per_second": memory_increase / duration
                }
                
                print(f"    Memory increase: {memory_increase:.2f} MB ({memory_increase/duration:.2f} MB/s)")
        
        self.results["memory_usage"] = results
        return results
    
    def run_all_benchmarks(self):
        """Run all benchmarks."""
        print("🎵 Hum-to-Music AI Performance Benchmarks")
        print("=" * 50)
        
        try:
            self.benchmark_audio_durations()
            print()
            
            self.benchmark_quality_settings()
            print()
            
            self.benchmark_melodies_vs_tones()
            print()
            
            self.benchmark_memory_usage()
            print()
            
            self.print_summary()
            
        finally:
            self.cleanup()
    
    def print_summary(self):
        """Print benchmark summary."""
        print("📈 Benchmark Summary")
        print("=" * 30)
        
        if "audio_durations" in self.results:
            print("\nAudio Duration Performance:")
            for duration, metrics in self.results["audio_durations"].items():
                ratio = metrics["real_time_ratio"]
                status = "⚡ Fast" if ratio < 2 else "🐌 Slow" if ratio > 5 else "✅ Good"
                print(f"  {duration}s audio: {metrics['avg_time']:.2f}s avg ({ratio:.1f}x) {status}")
        
        if "quality_settings" in self.results:
            print("\nQuality Settings Performance:")
            for quality, metrics in self.results["quality_settings"].items():
                print(f"  {quality}: {metrics['avg_time']:.2f}s avg")
        
        if "memory_usage" in self.results:
            print("\nMemory Usage:")
            for duration, metrics in self.results["memory_usage"].items():
                print(f"  {duration}: +{metrics['increase_mb']:.1f} MB")
        
        print("\n🎯 Recommendations:")
        
        # Performance recommendations
        if "audio_durations" in self.results:
            avg_ratios = [m["real_time_ratio"] for m in self.results["audio_durations"].values()]
            if avg_ratios:
                avg_ratio = statistics.mean(avg_ratios)
                if avg_ratio > 5:
                    print("  • Consider using 'fast' quality preset for better performance")
                elif avg_ratio < 1:
                    print("  • Excellent performance! Consider using 'high_quality' preset")
                else:
                    print("  • Performance is good with current settings")
        
        # Memory recommendations
        if "memory_usage" in self.results:
            max_increase = max([m["increase_mb"] for m in self.results["memory_usage"].values()], default=0)
            if max_increase > 200:
                print("  • High memory usage detected. Process shorter audio segments for large files")
            else:
                print("  • Memory usage is within acceptable limits")


def main():
    """Run benchmarks."""
    if not IMPORTS_AVAILABLE:
        print("❌ Required modules not available. Please install dependencies first.")
        return
    
    runner = BenchmarkRunner()
    runner.run_all_benchmarks()


if __name__ == "__main__":
    main()
