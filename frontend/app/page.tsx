import AuthGuard from '@/components/AuthGuard';
import StoryWorkspace from '@/components/StoryWorkspace';

export default function Home() {
  return (
    <AuthGuard>
      <StoryWorkspace />
    </AuthGuard>
  );
}
