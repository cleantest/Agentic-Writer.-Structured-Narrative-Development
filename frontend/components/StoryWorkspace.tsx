'use client';

import Image from 'next/image';
import { useAuth } from '@/contexts/AuthContext';
import { useStoryState } from '@/hooks/useStoryState';
import type { AgeBand, Genre } from '@/types/story';
import StorySetupForm from './StorySetupForm';
import OutlineViewer from './OutlineViewer';
import SceneWriter from './SceneWriter';
import RevisionPanel from './RevisionPanel';
import { hasOutline, hasCurrentScene } from '@/lib/storyState';
import owlet from './owlet.jpg';

export default function StoryWorkspace() {
  const { user, logout } = useAuth();
  const { story, isLoading, error, handleGenerateOutline, handleGenerateScene, handleReviseScene, acceptRevision, updateCurrentSceneText, clearError, resetStory } = useStoryState();

  const handleSetupSubmit = async (age_band: AgeBand, genre: Genre, seed: string) => {
    await handleGenerateOutline({ age_band, genre, seed });
  };

  const handleSceneChange = (text: string) => {
    updateCurrentSceneText(text);
  };

  const showAdultGenres = !!user && user.age >= 16;
  const canExport = !!(story.outline || story.scenes.length > 0 || story.scene_text || story.revised_text);

  const handleExportPdf = async () => {
    const { jsPDF } = await import('jspdf');
    const doc = new jsPDF();
    const margin = 14;
    const lineHeight = 7;
    let y = margin;

    const addSection = (title: string, body: string) => {
      if (!body.trim()) return;
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(12);
      if (y > 270) {
        doc.addPage();
        y = margin;
      }
      doc.text(title, margin, y);
      y += lineHeight;

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      const lines = doc.splitTextToSize(body, 180) as string[];
      for (const line of lines) {
        if (y > 280) {
          doc.addPage();
          y = margin;
        }
        doc.text(line, margin, y);
        y += 5.5;
      }
      y += 3;
    };

    addSection('Story Details', `Age Band: ${story.age_band ?? '-'}\nGenre: ${story.genre ?? '-'}\nSeed: ${story.seed || '-'}`);
    addSection('Outline', story.outline ?? '');
    if (story.beats.length > 0) {
      const beatsText = story.beats.map((b) => `${b.order}. ${b.description}`).join('\n');
      addSection('Story Beats', beatsText);
    }
    if (story.scenes.length > 0) {
      for (const scene of story.scenes) {
        addSection(`Scene ${scene.scene_number}`, scene.scene_text);
      }
    } else {
      addSection(`Scene ${story.scene_number}`, story.scene_text ?? '');
    }
    addSection('Unaccepted Revised Scene (Draft)', story.revised_text ?? '');

    const filename = `story-export-${new Date().toISOString().slice(0, 10)}.pdf`;
    doc.save(filename);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-brown-100 to-brown-200">
      <header className="bg-brown-900 text-white shadow-soft sticky top-0 z-10 border-b border-brown-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-4 animate-fade-in">
              <div className="flex-none overflow-hidden border border-grey-300 bg-white p-1 shadow-soft">
                <Image src={owlet} alt="Owlet Logo" width={80} height={80} className="h-16 w-16 md:h-20 md:w-20 object-contain" />
              </div>
              <h1 className="text-3xl font-bold text-white tracking-tight">Wan-Shi Tong Library</h1>
            </div>
            <div className="flex items-center gap-2">
              {canExport && (
                <button onClick={handleExportPdf} className="btn-secondary-grey text-sm px-4 py-2">
                  Export PDF
                </button>
              )}
              {hasOutline(story) && <button onClick={resetStory} className="btn-secondary-grey text-sm px-4 py-2">New Story</button>}
              <button onClick={() => { logout(); window.location.href = '/login'; }} className="btn-secondary-grey text-sm px-4 py-2">Log out</button>
            </div>
          </div>
        </div>
      </header>

      {error && <div className="max-w-7xl mx-auto px-4 mt-4 text-danger-700">{error} <button onClick={clearError}>x</button></div>}

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-3">
            <StorySetupForm onSubmit={handleSetupSubmit} isLoading={isLoading} showAdultGenres={showAdultGenres} />
          </div>
          <div className="lg:col-span-6 space-y-6">
            {hasOutline(story) && story.outline && (
              <OutlineViewer outline={story.outline} beats={story.beats} onWriteScene={handleGenerateScene} isLoading={isLoading} currentSceneNumber={story.scene_number} />
            )}
            {hasCurrentScene(story) && story.scene_text && (
              <SceneWriter sceneNumber={story.scene_number} sceneText={story.scene_text} onSceneChange={handleSceneChange} onNextScene={() => handleGenerateScene(story.scene_number + 1)} isLoading={isLoading} />
            )}
          </div>
          <div className="lg:col-span-3">
            <RevisionPanel onRevise={handleReviseScene} revisedText={story.revised_text} onAcceptRevision={acceptRevision} isLoading={isLoading} hasScene={hasCurrentScene(story)} />
          </div>
        </div>
      </main>
    </div>
  );
}

