param([int]$Part = 1)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$group = Get-Content -LiteralPath (Join-Path $PSScriptRoot "speech$Part.json") -Encoding UTF8 -Raw | ConvertFrom-Json -NoEnumerate
$first = @(1,9,17,22)[$Part-1]
$cache = Join-Path ([IO.Path]::GetTempPath()) 'iot-class-narration-20261128'
[void](New-Item -ItemType Directory -Force -Path $cache)
$s = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $s.SelectVoice('Microsoft An')
    $s.Rate = 0
    $fmt = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(22050,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
    for ($j=0; $j -lt $group.Count;$j++) {
        for ($scene=0;$scene -lt 3;$scene++) {
            $sentences = $group[$j][$scene] -split '\|'
            for ($line=0;$line -lt $sentences.Length;$line++) {
                $name = '{0:00}-{1}-{2}.wav' -f ($first+$j),$scene,$line
                $path = Join-Path $cache $name
                $s.SetOutputToWaveFile($path,$fmt)
                $s.Speak($sentences[$line])
                $s.SetOutputToNull()
            }
        }
    }
} finally { $s.Dispose() }
