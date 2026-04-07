'use client';

/**
 * Outline Viewer Component
 * Displays generated story outline and structured beats
 */

import { StoryBeat } from '@/types/story';

interface OutlineViewerProps {
  outline: string;
  beats: StoryBeat[];
  onWriteScene: (sceneNumber: number) => void;
  isLoading: boolean;
  currentSceneNumber: number;
}

export default function OutlineViewer({
  outline,
  beats,
  onWriteScene,
  isLoading,
  currentSceneNumber,
}: OutlineViewerProps) {
  return (
    <div className="card animate-fade-in">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-neutral-900 mb-2">Story Outline</h2>
        <p className="text-neutral-600">Your story structure and key plot points</p>
      </div>

      {/* Outline Text */}
      <div className="mb-8">
        <div className="bg-grey-50 rounded-lg p-6 border border-grey-200 font-serif text-neutral-800 leading-relaxed">
          {outline}
        </div>
      </div>

      {/* Story Beats */}
      {beats.length > 0 && (
        <div>
          <h3 className="text-xl font-semibold text-neutral-900 mb-4">Story Beats</h3>
          <div className="space-y-3">
            {beats.map((beat) => (
              <div
                key={beat.id}
                className={`flex items-start gap-4 p-4 rounded-lg border transition-all duration-200 ${
                  currentSceneNumber === beat.order
                    ? 'bg-grey-50 border-grey-200 shadow-soft'
                    : 'bg-grey-100 border-grey-200 hover:bg-grey-200'
                }`}
              >
                <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold ${
                  currentSceneNumber === beat.order
                    ? 'bg-grey-700 text-white'
                    : 'bg-grey-200 text-grey-700'
                }`}>
                  {beat.order}
                </div>
                <div className="flex-1">
                  <p className="text-neutral-800 font-medium mb-2">{beat.description}</p>
                  {currentSceneNumber === beat.order && (
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-grey-200 text-grey-800">
                      Currently Writing
                    </span>
                  )}
                </div>
                <button
                  onClick={() => onWriteScene(beat.order)}
                  disabled={isLoading}
                  className="btn-primary text-sm px-4 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isLoading ? 'Writing...' : 'Write Scene'}
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
