'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { APIRequestError } from '@/lib/api';

type Mode = 'signin' | 'register';

export default function LoginPage() {
  const { user, loading: authLoading, login, register } = useAuth();
  const router = useRouter();
  const [mode, setMode] = useState<Mode>('signin');
  const [name, setName] = useState('');
  const [age, setAge] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && user) router.replace('/');
  }, [authLoading, user, router]);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === 'signin') {
        await login({ email: email.trim(), password });
      } else {
        const ageNum = parseInt(age, 10);
        if (Number.isNaN(ageNum) || ageNum < 1) {
          setError('Please enter a valid age.');
          setSubmitting(false);
          return;
        }
        await register({ name: name.trim(), age: ageNum, email: email.trim().toLowerCase(), password });
      }
      window.location.href = '/';
    } catch (err) {
      setError(err instanceof APIRequestError ? err.message : err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setSubmitting(false);
    }
  };

  if (authLoading) return <div className="min-h-screen flex items-center justify-center">Loading…</div>;
  if (user) return null;

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-brown-100 to-brown-200">
      <div className="card w-full max-w-md">
        <h1 className="text-xl font-semibold mb-4">Log in / Sign up</h1>
        <div className="flex gap-2 mb-4">
          <button type="button" onClick={() => setMode('signin')} className="btn-secondary-grey text-sm px-3 py-2">Log in</button>
          <button type="button" onClick={() => setMode('register')} className="btn-secondary-grey text-sm px-3 py-2">Sign up</button>
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          {mode === 'register' && (
            <>
              <input className="input-field bg-white" placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} />
              <input className="input-field bg-white" placeholder="Age" type="number" value={age} onChange={(e) => setAge(e.target.value)} />
            </>
          )}
          <input className="input-field bg-white" placeholder="you@gmail.com" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <input className="input-field bg-white" placeholder="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />

          {error && <p className="text-sm text-danger-700">{error}</p>}
          <button type="submit" disabled={submitting} className="w-full btn-primary disabled:opacity-50">
            {submitting ? 'Opening workspace...' : mode === 'signin' ? 'Log in' : 'Sign up'}
          </button>
        </form>

        <p className="text-center text-sm text-neutral-500 mt-4"><Link href="/">Home</Link></p>
      </div>
    </div>
  );
}

