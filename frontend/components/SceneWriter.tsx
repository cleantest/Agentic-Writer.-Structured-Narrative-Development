'use client';

/**
 * Scene Writer Component
 * Displays and allows editing of generated scene content
 */

import { useState, useEffect } from 'react';

interface SceneWriterProps {
  sceneNumber: number;
  sceneText: string;
  onSceneChange: (text: string) => void;
  onNextScene: () => void;
  isLoading: boolean;
}

export default function SceneWriter({
  sceneNumber,
  sceneText,
  onSceneChange,
  onNextScene,
  isLoading,
}: SceneWriterProps) {
  const [editableText, setEditableText] = useState(sceneText);

  // Update editable text when scene text changes
  useEffect(() => {
    setEditableText(sceneText);
  }, [sceneText]);

  const handleTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newText = e.target.value;
    setEditableText(newText);
    onSceneChange(newText);
  };

  return (
    <div className="card animate-fade-in">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-semibold text-neutral-900">Scene {sceneNumber}</h2>
          <p className="text-neutral-600 mt-1">Write and refine your story scene</p>
        </div>
        <div className="text-right">
          <div className="text-2xl font-bold text-grey-600">{editableText.length}</div>
          <div className="text-sm text-grey-500">characters</div>
        </div>
      </div>

      {/* Editable Scene Text */}
      <div className="mb-6">
        <textarea
          value={editableText}
          onChange={handleTextChange}
          className="w-full h-96 px-6 py-4 border border-grey-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-grey-500 focus:border-transparent resize-none font-serif text-neutral-800 leading-relaxed text-lg bg-white"
          placeholder="Scene content will appear here..."
        />
      </div>

      {/* Action Buttons */}
      <div className="flex gap-4">
        <button
          onClick={onNextScene}
          disabled={isLoading}
          className="flex-1 btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <div className="flex items-center justify-center">
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Generating Next Scene...
            </div>
          ) : (
            <div className="flex items-center justify-center">
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
              Generate Scene {sceneNumber + 1}
            </div>
          )}
        </button>
      </div>

      {/* Helper Text */}
      <div className="mt-4 p-4 bg-grey-50 rounded-lg border border-grey-200">
        <div className="flex items-start">
          <svg className="w-5 h-5 text-grey-600 mt-0.5 mr-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div>
            <p className="text-sm text-grey-700 font-medium mb-1">Pro Tip</p>
            <p className="text-sm text-grey-600">
              You can edit the scene text directly. Use the revision panel below to request AI-assisted improvements and refinements.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
