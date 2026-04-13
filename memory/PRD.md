# Robot Songs - PRD

## Problem Statement
Build a high-end, professional AI Music Authenticity & Forensic Analysis Dashboard with Cyber-Noir aesthetic. Brand: "Robot Songs" with RS logo. Deep navy/charcoal backgrounds, neon cyan accents, glassmorphism, monospace forensic data. SPA with drag-and-drop upload, URL analysis, animated Authenticity Meter, Waveform Visualizer, 4 data breakdown cards, Project History with certificate download.

## Architecture
- **Frontend**: React SPA with Tailwind CSS, framer-motion, lucide-react
- **Backend**: FastAPI with GPT-5.2 via emergentintegrations
- **Database**: MongoDB (scans collection)
- **AI**: OpenAI GPT-5.2 for forensic analysis via Emergent LLM Key

## User Personas
- Music producers checking track authenticity
- Record labels verifying AI content
- Content moderators detecting AI-generated music

## Core Requirements
- Drag-and-drop audio file upload
- URL analysis (YouTube/SoundCloud/Spotify)
- Real-time AI-powered forensic analysis
- Animated circular Authenticity Meter
- Waveform Visualizer with artifact highlighting
- 4 metric cards: Vocal Purity, Instrumental Logic, Spectral Consistency, Confidence Score
- Scan history with certificate download
- Mobile responsive
- Open access (no auth)

## What's Been Implemented (Feb 2026)
- Full SPA dashboard with Cyber-Noir glassmorphism design
- RS logo with neon cyan glow
- Scanner Hero with drag-and-drop + URL input
- GPT-5.2 powered analysis (real AI integration)
- Animated SVG Authenticity Meter
- Waveform Visualizer with artifact detection
- 4 data breakdown cards with color-coded scores
- Project History table with certificate download (.txt)
- Mobile responsive layout
- **Real DSP Forensic Analysis via librosa (Feb 2026):**
  - MFCC Stability Analysis (formant variance detection)
  - Biological Friction Test (Jitter & Shimmer)
  - Breath & Silence Detection (room ambience vs generated silence)
  - Neural Haze scanning (16k-22kHz mel-spectrogram artifacts)
  - Lossy Codec Analysis (banding, hard cutoff, multi-pass detection)
  - Prosody & Emotional Drift (pitch variation, energy drift, tempo regularity)
  - Detection Triggers system with severity levels
  - Overall Forensic Confidence scoring (weighted component analysis)
  - Real waveform envelope extraction from audio data
  - Collapsible forensic detail panels with per-coefficient MFCC visualization
- All tests passing (100% backend, frontend, integration, DSP)

## Prioritized Backlog
- P1: Audio waveform rendering from actual file data (currently simulated)
- P1: Rate limiting for API abuse prevention
- P2: Share analysis results via link
- P2: Comparison mode (compare two tracks)
- P3: Batch analysis of multiple files
- P3: Dark/light theme toggle

## Next Tasks
- Add share/export functionality for analysis results
- Implement comparison mode for two tracks side-by-side
- Add more detailed artifact visualization overlays
