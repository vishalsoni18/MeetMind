"""
Script using Windows Speech Synthesizer (SAPI) to generate a realistic 1-2 minute
spoken meeting audio recording (.wav) from the sample transcript.
Requires no extra installations (uses built-in Windows System.Speech).
"""

import subprocess
from pathlib import Path
from sample_meeting import SAMPLE_TRANSCRIPT


def generate_meeting_audio_windows(output_wav: str = "sample_data/meeting_recording_1min.wav"):
    output_path = Path(output_wav).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Clean transcript for clean speech
    lines = [line.strip() for line in SAMPLE_TRANSCRIPT.split("\n") if line.strip()]
    speech_text = " ".join(lines).replace('"', '""')
    
    ps_script = f"""
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = 0
$synth.SetOutputToWaveFile('{str(output_path).replace("'", "''")}')
$synth.Speak("{speech_text}")
$synth.Dispose()
Write-Output "SUCCESS"
"""
    print(f"Generating realistic speech audio (~1-2 minutes)...")
    res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
    if "SUCCESS" in res.stdout and output_path.exists():
        size_kb = output_path.stat().st_size / 1024
        print(f"[OK] Audio generated successfully at:\n{output_path}\nSize: {size_kb:.1f} KB")
        return output_path
    else:
        print("PowerShell TTS failed:", res.stderr)
        return None


if __name__ == "__main__":
    generate_meeting_audio_windows()
