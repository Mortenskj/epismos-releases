<#
Scratch voiceover with a Windows voice: offline, free, one WAV per line (01.wav, 02.wav, ...).
Windows only (System.Speech). On other systems, record or synthesize the lines elsewhere and save
them as 01.wav, 02.wav, ... in the project's voice folder.
  pwsh -NoProfile -File say.ps1 -LinesFile projects\<slug>\voice.txt -Out projects\<slug>\voice
  pwsh -NoProfile -File say.ps1 -Lines "Første linje", "Anden linje" -Out projects\<slug>\voice [-Rate 1]
Default voice is the Danish "Microsoft Helle". Replace any WAV with your own recording under the
same name and re-render: the scene re-times itself from the file lengths. Choose a fresh output
directory to regenerate scratch takes. Existing numbered recordings are preserved.
#>
param(
  [Parameter(Mandatory)][string]$Out,
  [string[]]$Lines,
  [string]$LinesFile,
  [string]$Voice = 'Microsoft Helle',
  [ValidateRange(-10, 10)][int]$Rate = 0
)
$ErrorActionPreference = 'Stop'
if ($LinesFile) { $Lines = Get-Content -Encoding utf8 -LiteralPath $LinesFile | Where-Object { $_.Trim() } }
if (-not $Lines) { throw 'Need -Lines or -LinesFile with at least one line.' }

$outputDir = (New-Item -ItemType Directory -Force -Path $Out).FullName
$existing = Get-ChildItem -LiteralPath $outputDir -File | Where-Object { $_.Name -match '^\d+\.(wav|mp3|m4a)$' } | Select-Object -First 1
if ($existing) { throw "A numbered recording already exists ($($existing.Name)). Choose a fresh output directory." }

Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$stage = $null
try {
  $s.SelectVoice($Voice)
  $s.Rate = $Rate
  $fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(48000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
  $stage = New-Item -ItemType Directory -Path (Join-Path $outputDir ([guid]::NewGuid().ToString()))
  for ($i = 0; $i -lt $Lines.Count; $i++) {
    $file = Join-Path $stage.FullName ('{0:00}.wav' -f ($i + 1))
    $s.SetOutputToWaveFile($file, $fmt)
    $s.Speak($Lines[$i].Trim())
    $s.SetOutputToNull()
    $sec = ((Get-Item -LiteralPath $file).Length - 44) / (48000 * 2)
    '{0}  {1,5:N2} s  {2}' -f (Split-Path -Leaf $file), $sec, $Lines[$i].Trim()
  }
  foreach ($take in (Get-ChildItem -LiteralPath $stage.FullName -File | Sort-Object Name)) {
    # The two-argument Move fails if another process created the target after our first check.
    [System.IO.File]::Move($take.FullName, (Join-Path $outputDir $take.Name))
  }
} finally {
  $s.Dispose()
  if ($stage) { Remove-Item -LiteralPath $stage.FullName -Recurse -Force }
}
