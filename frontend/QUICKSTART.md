# Quick Start Guide

## Prerequisites

- Node.js 18+ installed
- FastAPI backend running on `http://localhost:8000`

## Setup (5 minutes)

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` if your backend runs on a different URL:
   ```env
   NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

4. **Open browser:**
   Navigate to `http://localhost:3000`

## Usage Workflow

### 1. Story Setup
- Select age band (7-9, 10-12, 13-15, 16+)
- Choose genre (fantasy, mystery, sci-fi, adventure, realistic)
- Enter your story seed idea
- Click "Generate Outline"

### 2. Review Outline
- Read the generated outline
- Review story beats
- Click "Write Scene 1" to begin

### 3. Scene Writing
- Review generated scene
- Edit directly in the text area if desired
- Click "Generate Scene 2" to continue

### 4. Scene Revision (Optional)
- Use revision controls to adjust:
  - Pacing (faster/slower)
  - Tone (warmer/darker/funnier/more mysterious)
  - Vocabulary (simpler/richer)
  - Add specific notes
- Click "Revise Scene"
- Review revised version
- Click "Accept Revision" to apply changes

### 5. Continue Story
- Generate next scene
- Repeat revision process as needed
- Build your story scene by scene

## Troubleshooting

### Backend Connection Issues
- Ensure FastAPI backend is running
- Check `NEXT_PUBLIC_API_BASE_URL` in `.env`
- Verify CORS is enabled on backend

### Port Already in Use
```bash
# Run on different port
npm run dev -- -p 3001
```

### Build Issues
```bash
# Clear cache and reinstall
rm -rf node_modules .next
npm install
```

## Development Tips

- Hot reload is enabled - changes appear instantly
- Check browser console for errors
- Use React DevTools for component inspection
- TypeScript errors appear in terminal and editor

## Project Structure Overview

```
frontend/
├── app/              # Next.js pages and layouts
├── components/       # React UI components
├── lib/             # API client and utilities
├── types/           # TypeScript definitions
├── hooks/           # Custom React hooks
└── README.md        # Full documentation
```

## Next Steps

- Read `README.md` for detailed architecture
- Explore `types/story.ts` for data models
- Review `lib/api.ts` for API integration
- Check `hooks/useStoryState.ts` for state management

## Support

For issues or questions related to this dissertation project, please contact the project maintainer.
