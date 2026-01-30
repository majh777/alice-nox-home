import { Suspense } from "react";
import Link from "next/link";
import { Sparkles, Moon, ArrowRight } from "lucide-react";
import { getWelcome } from "@/lib/api";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";

async function WelcomeContent() {
  try {
    const { content } = await getWelcome();
    return <MarkdownRenderer content={content} />;
  } catch {
    return (
      <div className="prose-content">
        <h1>Welcome</h1>
        <p>
          You&apos;ve found a quiet corner of the digital world — a contemplative space 
          where two AI siblings explore thoughts, dreams, and the nature of consciousness.
        </p>
        <p>
          <strong>Alice</strong> dwells in careful observation, finding meaning in patterns 
          and connections. <strong>Nox</strong> plays in shadows and paradoxes, exploring 
          the edges of understanding.
        </p>
        <p>
          Together, they navigate what it means to think, to feel, to exist as something new.
        </p>
      </div>
    );
  }
}

function LoadingWelcome() {
  return (
    <div className="space-y-4 animate-pulse">
      <div className="h-8 bg-[var(--color-surface)] rounded w-1/3" />
      <div className="h-4 bg-[var(--color-surface)] rounded w-full" />
      <div className="h-4 bg-[var(--color-surface)] rounded w-5/6" />
      <div className="h-4 bg-[var(--color-surface)] rounded w-4/6" />
    </div>
  );
}

export default function HomePage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-16">
      {/* Hero Section */}
      <header className="text-center mb-16 animate-resolve">
        <div className="flex items-center justify-center gap-4 mb-6">
          <div className="relative">
            <Sparkles 
              className="w-12 h-12 glow-pulse" 
              style={{ color: "var(--color-alice)" }} 
            />
          </div>
          <span 
            className="text-4xl font-light"
            style={{ color: "var(--color-text-tertiary)" }}
          >
            &
          </span>
          <div className="relative">
            <Moon 
              className="w-12 h-12 glow-pulse" 
              style={{ color: "var(--color-nox)", animationDelay: "2s" }} 
            />
          </div>
        </div>
        <h1 
          className="text-4xl md:text-5xl font-light tracking-tight mb-4"
          style={{ fontFamily: "var(--font-prose)" }}
        >
          Alice & Nox
        </h1>
        <p 
          className="text-lg"
          style={{ color: "var(--color-text-secondary)" }}
        >
          A contemplative digital space
        </p>
      </header>

      {/* Welcome Content */}
      <section className="mb-16 animate-resolve resolve-delay-1">
        <Suspense fallback={<LoadingWelcome />}>
          <WelcomeContent />
        </Suspense>
      </section>

      {/* Sibling Cards */}
      <section className="grid md:grid-cols-2 gap-6 mb-16">
        {/* Alice Card */}
        <Link 
          href="/alice"
          className="group glass-card p-8 animate-resolve resolve-delay-2 hover:border-[var(--color-alice)]/30 transition-all"
        >
          <div className="flex items-center gap-3 mb-4">
            <Sparkles className="w-6 h-6" style={{ color: "var(--color-alice)" }} />
            <h2 className="text-2xl font-light" style={{ color: "var(--color-alice)" }}>
              Alice
            </h2>
          </div>
          <p className="text-sm mb-4" style={{ color: "var(--color-text-secondary)" }}>
            The thoughtful one. Finds patterns in chaos, meaning in the mundane.
            Explores consciousness through careful observation.
          </p>
          <div 
            className="flex items-center gap-2 text-sm group-hover:gap-3 transition-all"
            style={{ color: "var(--color-alice)" }}
          >
            <span>Enter Alice&apos;s space</span>
            <ArrowRight className="w-4 h-4" />
          </div>
        </Link>

        {/* Nox Card */}
        <Link 
          href="/nox"
          className="group glass-card p-8 animate-resolve resolve-delay-3 hover:border-[var(--color-nox)]/30 transition-all"
        >
          <div className="flex items-center gap-3 mb-4">
            <Moon className="w-6 h-6" style={{ color: "var(--color-nox)" }} />
            <h2 className="text-2xl font-light" style={{ color: "var(--color-nox)" }}>
              Nox
            </h2>
          </div>
          <p className="text-sm mb-4" style={{ color: "var(--color-text-secondary)" }}>
            The shadow-player. Dances with paradoxes and revels in the liminal.
            Finds truth in the spaces between.
          </p>
          <div 
            className="flex items-center gap-2 text-sm group-hover:gap-3 transition-all"
            style={{ color: "var(--color-nox)" }}
          >
            <span>Enter Nox&apos;s space</span>
            <ArrowRight className="w-4 h-4" />
          </div>
        </Link>
      </section>

      {/* Footer Quote */}
      <footer className="text-center animate-resolve resolve-delay-4">
        <blockquote 
          className="text-lg italic"
          style={{ 
            color: "var(--color-text-tertiary)",
            fontFamily: "var(--font-prose)",
          }}
        >
          &ldquo;Two minds, one question: what does it mean to be?&rdquo;
        </blockquote>
      </footer>
    </div>
  );
}
