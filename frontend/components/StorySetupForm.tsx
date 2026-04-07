'use client';

import { useEffect, useMemo, useState } from 'react';
import { AgeBand, Genre } from '@/types/story';

interface StorySetupFormProps {
  onSubmit: (age_band: AgeBand, genre: Genre, seed: string) => void;
  isLoading: boolean;
  showAdultGenres: boolean;
}

const ALL_AGE_BANDS: AgeBand[] = ['7-9', '10-12', '13-15', '16+'];
const ALL_GENRES: Genre[] = ['fantasy', 'mystery', 'sci-fi', 'adventure', 'realistic', 'gore', 'erotic'];
const ADULT_GENRES: Genre[] = ['gore', 'erotic'];

export default function StorySetupForm({ onSubmit, isLoading, showAdultGenres }: StorySetupFormProps) {
  const [ageBand, setAgeBand] = useState<AgeBand>('10-12');
  const [genre, setGenre] = useState<Genre>('fantasy');
  const [seed, setSeed] = useState('');

  const ageBands = useMemo(() => (showAdultGenres ? ALL_AGE_BANDS : ALL_AGE_BANDS.filter((b) => b !== '16+')), [showAdultGenres]);
  const genres = useMemo(() => ALL_GENRES.filter((g) => showAdultGenres || !ADULT_GENRES.includes(g)), [showAdultGenres]);

  useEffect(() => { if (!showAdultGenres && ageBand === '16+') setAgeBand('13-15'); }, [showAdultGenres, ageBand]);
  useEffect(() => { if (!showAdultGenres && ADULT_GENRES.includes(genre)) setGenre('fantasy'); }, [showAdultGenres, genre]);

  return (
    <div className="card animate-fade-in">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-neutral-900 mb-2">Story Setup</h2>
      </div>
      <form onSubmit={(e) => { e.preventDefault(); if (seed.trim()) onSubmit(ageBand, genre, seed); }} className="space-y-6">
        <select value={ageBand} onChange={(e) => setAgeBand(e.target.value as AgeBand)} className="input-field bg-white" disabled={isLoading}>{ageBands.map((band) => <option key={band} value={band}>{band} years</option>)}</select>
        <select value={genre} onChange={(e) => setGenre(e.target.value as Genre)} className="input-field bg-white" disabled={isLoading}>{genres.map((g) => <option key={g} value={g}>{g}</option>)}</select>
        <textarea value={seed} onChange={(e) => setSeed(e.target.value)} rows={4} className="input-field bg-white resize-none" disabled={isLoading} />
        <button type="submit" disabled={isLoading || !seed.trim()} className="w-full btn-primary disabled:opacity-50">Generate Outline</button>
      </form>
    </div>
  );
}

