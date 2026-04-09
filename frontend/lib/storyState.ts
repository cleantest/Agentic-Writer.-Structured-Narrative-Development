/**
 * Story state management utilities
 * Provides helper functions for initializing and managing story state
 */

import { StoryState, StoryBeat, Feedback } from '@/types/story';

/**
 * Create initial empty story state
 */
export function createInitialStoryState(): StoryState {
  return {
    age_band: null,
    genre: null,
    seed: '',
    outline: null,
    beats: [],
    scene_number: 1,
    scene_text: null,
    scenes: [],
    revised_text: null,
    feedback: null,
  };
}

/**
 * Create initial feedback structure with default values
 */
export function createInitialFeedback(): Feedback {
  return {
    pacing: 'same',
    tone: 'same',
    vocabulary: 'same',
    notes: '',
  };
}

/**
 * Convert beat strings to structured StoryBeat objects
 */
export function createStoryBeats(beatDescriptions: string[]): StoryBeat[] {
  return beatDescriptions.map((description, index) => ({
    id: `beat-${index + 1}`,
    description,
    order: index + 1,
  }));
}

/**
 * Check if story setup is complete
 */
export function isSetupComplete(state: StoryState): boolean {
  return !!(state.age_band && state.genre && state.seed.trim());
}

/**
 * Check if outline has been generated
 */
export function hasOutline(state: StoryState): boolean {
  return !!(state.outline && state.beats.length > 0);
}

/**
 * Check if current scene has been generated
 */
export function hasCurrentScene(state: StoryState): boolean {
  return !!state.scene_text;
}

/**
 * Check if scene has been revised
 */
export function hasRevision(state: StoryState): boolean {
  return !!state.revised_text;
}
