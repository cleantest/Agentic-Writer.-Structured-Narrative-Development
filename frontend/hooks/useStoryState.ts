'use client';

import { useState, useCallback } from 'react';
import { StoryState, AgeBand, Genre, Feedback } from '@/types/story';
import { generateOutline, generateScene, reviseScene } from '@/lib/api';
import { createInitialStoryState, createStoryBeats } from '@/lib/storyState';

interface UseStoryStateReturn {
  story: StoryState;
  isLoading: boolean;
  error: string | null;
  updateSetup: (age_band: AgeBand, genre: Genre, seed: string) => void;
  handleGenerateOutline: (setup?: { age_band: AgeBand; genre: Genre; seed: string }) => Promise<void>;
  handleGenerateScene: (sceneNumber: number) => Promise<void>;
  handleReviseScene: (feedback: Feedback) => Promise<void>;
  acceptRevision: () => void;
  updateCurrentSceneText: (text: string) => void;
  clearError: () => void;
  resetStory: () => void;
}

export function useStoryState(): UseStoryStateReturn {
  const [story, setStory] = useState<StoryState>(createInitialStoryState());
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const updateSetup = useCallback((age_band: AgeBand, genre: Genre, seed: string) => {
    setStory((prev) => ({ ...prev, age_band, genre, seed }));
  }, []);

  const handleGenerateOutline = useCallback(async (setup?: { age_band: AgeBand; genre: Genre; seed: string }) => {
    const age_band = setup?.age_band ?? story.age_band;
    const genre = setup?.genre ?? story.genre;
    const seed = setup?.seed ?? story.seed;

    if (!age_band || !genre || !seed.trim()) {
      setError('Please complete all setup fields');
      return;
    }

    setIsLoading(true);
    setError(null);
    try {
      const response = await generateOutline({ age_band, genre, seed });
      const beats = createStoryBeats(response.beats);
      setStory((prev) => ({
        ...prev,
        age_band,
        genre,
        seed,
        outline: response.outline,
        beats,
        scene_number: 1,
        scene_text: null,
        scenes: [],
        revised_text: null,
        feedback: null,
      }));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate outline');
    } finally {
      setIsLoading(false);
    }
  }, [story.age_band, story.genre, story.seed]);

  const handleGenerateScene = useCallback(async (sceneNumber: number) => {
    if (!story.age_band || !story.genre || !story.outline) {
      setError('Story setup incomplete');
      return;
    }
    setIsLoading(true);
    setError(null);
    try {
      const previousScenes = story.scenes
        .filter((s) => s.scene_number < sceneNumber)
        .sort((a, b) => a.scene_number - b.scene_number)
        .map((s) => s.scene_text);
      const response = await generateScene({
        age_band: story.age_band,
        genre: story.genre,
        outline: story.outline,
        scene_number: sceneNumber,
        previous_scenes: previousScenes.length > 0 ? previousScenes : undefined,
      });
      setStory((prev) => {
        const existingIndex = prev.scenes.findIndex((s) => s.scene_number === response.scene_number);
        const nextScenes = [...prev.scenes];
        if (existingIndex >= 0) {
          nextScenes[existingIndex] = { scene_number: response.scene_number, scene_text: response.scene_text };
        } else {
          nextScenes.push({ scene_number: response.scene_number, scene_text: response.scene_text });
          nextScenes.sort((a, b) => a.scene_number - b.scene_number);
        }
        return {
          ...prev,
          scene_number: response.scene_number,
          scene_text: response.scene_text,
          scenes: nextScenes,
          revised_text: null,
        };
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate scene');
    } finally {
      setIsLoading(false);
    }
  }, [story.age_band, story.genre, story.outline, story.scenes]);

  const handleReviseScene = useCallback(async (feedback: Feedback) => {
    if (!story.age_band || !story.genre || !story.scene_text) {
      setError('No scene to revise');
      return;
    }
    setIsLoading(true);
    setError(null);
    try {
      const response = await reviseScene({ age_band: story.age_band, genre: story.genre, scene_text: story.scene_text, feedback });
      setStory((prev) => ({ ...prev, revised_text: response.revised_text, feedback }));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to revise scene');
    } finally {
      setIsLoading(false);
    }
  }, [story.age_band, story.genre, story.scene_text]);

  const acceptRevision = useCallback(() => {
    if (story.revised_text) {
      setStory((prev) => {
        const revised = prev.revised_text;
        if (!revised) return prev;
        const existingIndex = prev.scenes.findIndex((s) => s.scene_number === prev.scene_number);
        const nextScenes = [...prev.scenes];
        if (existingIndex >= 0) {
          nextScenes[existingIndex] = { scene_number: prev.scene_number, scene_text: revised };
        } else {
          nextScenes.push({ scene_number: prev.scene_number, scene_text: revised });
          nextScenes.sort((a, b) => a.scene_number - b.scene_number);
        }
        return {
          ...prev,
          scene_text: revised,
          scenes: nextScenes,
          revised_text: null,
        };
      });
    }
  }, [story.revised_text]);

  const updateCurrentSceneText = useCallback((text: string) => {
    setStory((prev) => {
      const existingIndex = prev.scenes.findIndex((s) => s.scene_number === prev.scene_number);
      const nextScenes = [...prev.scenes];
      if (existingIndex >= 0) {
        nextScenes[existingIndex] = { scene_number: prev.scene_number, scene_text: text };
      } else if (text.trim()) {
        nextScenes.push({ scene_number: prev.scene_number, scene_text: text });
        nextScenes.sort((a, b) => a.scene_number - b.scene_number);
      }
      return { ...prev, scene_text: text, scenes: nextScenes };
    });
  }, []);

  const clearError = useCallback(() => setError(null), []);
  const resetStory = useCallback(() => { setStory(createInitialStoryState()); setError(null); }, []);

  return { story, isLoading, error, updateSetup, handleGenerateOutline, handleGenerateScene, handleReviseScene, acceptRevision, updateCurrentSceneText, clearError, resetStory };
}

