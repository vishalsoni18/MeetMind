"""
Generate a realistic 2-person audio conversation between Vishal and Amit
discussing Amazon DevOps Engineer preparation roadmap.
Uses distinct speech synthesis voices/rates for each speaker.
"""

import subprocess
from pathlib import Path

CONVERSATION = [
    ("Vishal", "Hey Amit, thanks for taking the time to talk. I wanted to ask you about my preparation for becoming a DevOps engineer at Amazon."),
    
    ("Amit", "Hey Vishal, no problem. If Amazon is your target, I'd suggest you don't focus only on DevOps tools. You need strong fundamentals, especially Linux, networking, AWS, containers, Kubernetes, and scripting."),
    
    ("Vishal", "Yeah, I've been working mostly on AWS and Kubernetes. But I'm confused about what I should prioritize first. Should I go deeper into AWS or focus more on Kubernetes?"),
    
    ("Amit", "I'd prioritize AWS first. Make sure you really understand EC2, VPC, IAM, S3, RDS, Lambda, CloudWatch, load balancers, Auto Scaling, and Route 53. Don't just memorize services; understand why and when you'd use each one."),
    
    ("Vishal", "That makes sense. What about Kubernetes? I've used deployments, services, ConfigMaps, secrets, and some Helm, but I still feel like my Kubernetes knowledge isn't strong enough."),
    
    ("Amit", "Then build one proper project around it. Deploy a real application on Kubernetes, configure ingress, autoscaling, persistent storage, health checks, monitoring, and rolling deployments. You should be able to troubleshoot a failing pod without relying on tutorials."),
    
    ("Vishal", "Got it. I'm also learning Terraform and GitOps. Are those actually important for an Amazon DevOps role?"),
    
    ("Amit", "Definitely. Terraform is valuable because infrastructure as code is a core DevOps skill. GitOps is also useful, especially if you understand how tools like Argo CD fit into the deployment workflow. But don't collect tools just for your resume. You need to understand the underlying concepts."),
    
    ("Vishal", "Fair point. Now the thing I'm most worried about is DSA. For Amazon interviews, what topics should I give the highest priority?"),
    
    ("Amit", "Start with arrays and strings, then move to hash maps and sets, two pointers, sliding window, binary search, stacks and queues, linked lists, trees, heaps, graphs, and recursion. After that, focus on dynamic programming and backtracking."),
    
    ("Vishal", "So should I try to solve every type of DSA problem, or should I focus on patterns?"),
    
    ("Amit", "Definitely patterns. Don't chase a huge problem count without understanding what you're doing. If you can recognize sliding window, binary search on answer, BFS, DFS, heap, and interval patterns, you'll be much better prepared."),
    
    ("Vishal", "How many problems would you say are enough for interview preparation?"),
    
    ("Amit", "There isn't a magic number. I'd rather see you solve 200 carefully selected problems and be able to explain your approach than solve 500 randomly and forget most of them. Track the patterns and revisit problems you struggled with."),
    
    ("Vishal", "What about system design? Should I start learning that now or wait until I'm stronger in DSA?"),
    
    ("Amit", "Start with basic system design alongside your DevOps preparation. Learn scalability, load balancing, caching, databases, queues, APIs, availability, and fault tolerance. You don't need to become a distributed systems expert immediately."),
    
    ("Vishal", "Okay. If you had to give me a priority order for the next few months, what would it be?"),
    
    ("Amit", "I'd go with DSA first for interview readiness, then Linux and networking fundamentals, then AWS deeply, followed by Docker, Kubernetes, Terraform, CI/CD, and GitOps. Alongside that, build one serious cloud project that demonstrates everything."),
    
    ("Vishal", "That's actually much clearer. One last thing: what do you think is the biggest mistake people make when preparing for DevOps roles?"),
    
    ("Amit", "Trying to learn every DevOps tool without mastering the fundamentals. You don't need twenty tools. If you understand Linux, networking, cloud architecture, containers, infrastructure as code, CI/CD, monitoring, and troubleshooting, you already have a strong foundation."),
    
    ("Vishal", "Yeah, I've definitely been guilty of jumping between tools. I'll focus more on depth and actually building things."),
    
    ("Amit", "Exactly. And for Amazon specifically, practice explaining your projects clearly. Be ready to tell the interviewer what you built, why you chose the architecture, what went wrong, how you debugged it, and what you'd improve."),
    
    ("Vishal", "Thanks, Amit. I'll restructure my preparation around that. I'll focus on DSA patterns, strengthen AWS and Kubernetes, and build one solid end-to-end DevOps project."),
    
    ("Amit", "Sounds like a good plan, Vishal. Stay consistent, and don't measure your progress only by the number of tools or problems you've completed. Measure it by what you can actually build and explain."),
    
    ("Vishal", "Got it. Thanks again, Amit. I'll get started with it."),
    
    ("Amit", "Anytime, Vishal. Good luck with the preparation.")
]


def generate_two_speaker_audio(output_wav: str = "sample_data/two_speaker_meeting_1min.wav"):
    output_path = Path(output_wav).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Build PowerShell script with alternating voices/pitch
    ps_commands = [
        "Add-Type -AssemblyName System.Speech",
        "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer",
        f"$synth.SetOutputToWaveFile('{str(output_path).replace("'", "''")}')",
        "$voices = $synth.GetInstalledVoices()",
    ]

    for speaker, text in CONVERSATION:
        escaped_text = text.replace('"', '""').replace("'", "''")
        if speaker == "Vishal":
            # Voice 1 / Rate 0 (Vishal)
            ps_commands.append(f"""
if ($voices.Count -ge 1) {{ $synth.SelectVoice($voices[0].VoiceInfo.Name) }}
$synth.Rate = 0
$synth.Speak('{speaker}: {escaped_text}')
Start-Sleep -Milliseconds 350
""")
        else:
            # Voice 2 / Alternate voice or pitch/rate (Amit)
            ps_commands.append(f"""
if ($voices.Count -ge 2) {{ $synth.SelectVoice($voices[1].VoiceInfo.Name) }}
else {{ $synth.Rate = 1 }}
$synth.Speak('{speaker}: {escaped_text}')
Start-Sleep -Milliseconds 350
""")

    ps_commands.append("$synth.Dispose()")
    ps_commands.append('Write-Output "GENERATION_DONE"')

    full_ps = "\n".join(ps_commands)
    print("Generating Vishal & Amit 2-speaker meeting recording...")

    res = subprocess.run(["powershell", "-Command", full_ps], capture_output=True, text=True)
    if "GENERATION_DONE" in res.stdout and output_path.exists():
        size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"[OK] Generated 2-speaker audio successfully: {output_path} ({size_mb:.2f} MB)")
        return output_path
    else:
        print("Error generating audio:", res.stderr)
        return None


if __name__ == "__main__":
    generate_two_speaker_audio()
