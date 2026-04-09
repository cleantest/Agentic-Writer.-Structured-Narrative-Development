/**
 * Core type definitions for the AI Story Co-Creation System
 * These types define the structure of story state and API interactions
 */

// Age band options for age-adaptive content generation
export type AgeBand = '7-9' | '10-12' | '13-15' | '16+';

// Story genre options
export type Genre = 'fantasy' | 'mystery' | 'sci-fi' | 'adventure' | 'realistic' | 'gore' | 'erotic';

// Pacing feedback options for revision
export type PacingFeedback = 'faster' | 'slower' | 'same';

// Tone feedback options for revision
export type ToneFeedback = 'warmer' | 'darker' | 'funnier' | 'more mysterious' | 'same';

// Vocabulary complexity feedback for revision
export type VocabularyFeedback = 'simpler' | 'same' | 'richer';

/**
 * User feedback structure for scene revision
 * Captures user preferences for AI-assisted revision
 */
export interface Feedback {
  pacing: PacingFeedback;
  tone: ToneFeedback;
  vocabulary: VocabularyFeedback;
  notes: string; // Free-form notes for additional guidance
}

/**
 * Story beat represents a key narrative moment in the outline
 */
export interface StoryBeat {
  id: string;
  description: string;
  order: number;
}

export interface StoryScene {
  scene_number: number;
  scene_text: string;
}

/**
 * Complete story state model
 * Tracks the entire co-creation workflow from setup to revision
 */
export interface StoryState {
  // Story setup phase
  age_band: AgeBand | null;
  genre: Genre | null;
  seed: string; // Initial story idea from user
  
  // Outline generation phase
  outline: string | null; // Generated story outline
  beats: StoryBeat[]; // Structured story beats
  
  // Scene writing phase
  scene_number: number; // Current scene being worked on
  scene_text: string | null; // Generated scene content
  scenes: StoryScene[]; // All generated/edited scenes
  
  // Revision phase
  revised_text: string | null; // AI-revised scene content
  feedback: Feedback | null; // User feedback for revision
}

/**
 * API request/response types
 */

// Request to generate story outline
export interface GenerateOutlineRequest {
  age_band: AgeBand;
  genre: Genre;
  seed: string;
}

// Response from outline generation
export interface GenerateOutlineResponse {
  outline: string;
  beats: string[]; // Array of beat descriptions
}

// Request to generate a scene
export interface GenerateSceneRequest {
  age_band: AgeBand;
  genre: Genre;
  outline: string;
  scene_number: number;
  previous_scenes?: string[]; // Context from earlier scenes
}

// Response from scene generation
export interface GenerateSceneResponse {
  scene_text: string;
  scene_number: number;
}

// Request to revise a scene
export interface ReviseSceneRequest {
  age_band: AgeBand;
  genre: Genre;
  scene_text: string;
  feedback: Feedback;
}

// Response from scene revision
export interface ReviseSceneResponse {
  revised_text: string;
}

/**
 * API error response structure
 */
export interface APIError {
  detail: string;
  status?: number;
}
