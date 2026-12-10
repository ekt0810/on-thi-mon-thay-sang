param([Parameter(Mandatory)][string]$Data,[Parameter(Mandatory)][string]$Cache)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$source = Get-Content -LiteralPath $Data -Raw -Encoding utf8 | ConvertFrom-Json
[void](New-Item -ItemType Directory -Path $Cache -Force)
$voice = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voice.SelectVoice('Microsoft An')
    $voice.Rate=0
    $format=[System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(22050,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
    foreach($record in $source) {
        $voice.SetOutputToWaveFile((Join-Path $Cache ($record.id+'.wav')),$format)
        $voice.Speak($record.spoken)
        $voice.SetOutputToNull()
    }
} finally {$voice.Dispose()}
