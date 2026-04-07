'use client';

/**
 * Revision Panel Component
 * Captures user feedback for AI-assisted scene revision
 */

import { useState, useEffect } from 'react';
import { Feedback, PacingFeedback, ToneFeedback, VocabularyFeedback } from '@/types/story';
import { createInitialFeedback } from '@/lib/storyState';

interface RevisionPanelProps {
  onRevise: (feedback: Feedback) => void;
  revisedText: string | null;
  onAcceptRevision: () => void;
  isLoading: boolean;
  hasScene: boolean;
}

const PACING_OPTIONS: PacingFeedback[] = ['faster', 'slower', 'same'];
const TONE_OPTIONS: ToneFeedback[] = ['warmer', 'darker', 'funnier', 'more mysterious', 'same'];
const VOCABULARY_OPTIONS: VocabularyFeedback[] = ['simpler', 'same', 'richer'];

export default function RevisionPanel({
  onRevise,
  revisedText,
  onAcceptRevision,
  isLoading,
  hasScene,
}: RevisionPanelProps) {
  const [feedback, setFeedback] = useState<Feedback>(createInitialFeedback());

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onRevise(feedback);
  };

  const updateFeedback = <K extends keyof Feedback>(
    key: K,
    value: Feedback[K]
  ) => {
    setFeedback(prev => ({ ...prev, [key]: value }));
  };

  return (
    <div className="card animate-fade-in">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-neutral-900 mb-2">Revision Controls</h2>
        <p className="text-neutral-600">Fine-tune your scene with AI assistance</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Pacing Control */}
        <div>
          <label className="label">
            Pacing
          </label>
          <select
            value={feedback.pacing}
            onChange={(e) => updateFeedback('pacing', e.target.value as PacingFeedback)}
            className="input-field bg-white"
            disabled={!hasScene || isLoading}
          >
            {PACING_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option.charAt(0).toUpperCase() + option.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {/* Tone Control */}
        <div>
          <label className="label">
            Tone
          </label>
          <select
            value={feedback.tone}
            onChange={(e) => updateFeedback('tone', e.target.value as ToneFeedback)}
            className="input-field bg-white"
            disabled={!hasScene || isLoading}
          >
            {TONE_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option.charAt(0).toUpperCase() + option.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {/* Vocabulary Control */}
        <div>
          <label className="label">
            Vocabulary
          </label>
          <select
            value={feedback.vocabulary}
            onChange={(e) => updateFeedback('vocabulary', e.target.value as VocabularyFeedback)}
            className="input-field bg-white"
            disabled={!hasScene || isLoading}
          >
            {VOCABULARY_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option.charAt(0).toUpperCase() + option.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {/* Additional Notes */}
        <div>
          <label className="label">
            Additional Notes
          </label>
          <textarea
            value={feedback.notes}
            onChange={(e) => updateFeedback('notes', e.target.value)}
            placeholder="Any specific changes you'd like..."
            rows={3}
            className="input-field bg-white resize-none"
            disabled={!hasScene || isLoading}
          />
        </div>

        {/* Revise Button */}
        <button
          type="submit"
          disabled={!hasScene || isLoading}
          className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <div className="flex items-center justify-center">
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Revising Scene...
            </div>
          ) : (
            <div className="flex items-center justify-center">
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
              Revise Scene
            </div>
          )}
        </button>
      </form>

      {/* Revised Text Display */}
      {revisedText && (
        <div className="mt-8 pt-6 border-t border-neutral-200">
          <div className="mb-4">
            <h3 className="text-xl font-semibold text-neutral-900 mb-2">Revised Version</h3>
            <p className="text-neutral-600">AI-generated improvements based on your feedback</p>
          </div>
          <div className="bg-success-50 border border-success-200 rounded-lg p-6 mb-6">
            <div className="font-serif text-neutral-800 leading-relaxed whitespace-pre-wrap text-lg">
              {revisedText}
            </div>
          </div>
          <button
            onClick={onAcceptRevision}
            className="w-full bg-success-600 text-white px-6 py-3 rounded-lg font-medium shadow-soft hover:bg-success-700 hover:shadow-medium focus:ring-2 focus:ring-success-500 focus:ring-offset-2 transition-all duration-200"
          >
            <div className="flex items-center justify-center">
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              Accept Revision
            </div>
          </button>
        </div>
      )}
    </div>
  );
}
