import Link from "next/link";
import { Calendar, ArrowRight } from "lucide-react";
import { cn } from "@/lib/utils";

export interface ThoughtMeta {
  slug: string;
  title: string;
  date: string;
  excerpt?: string;
  tags?: string[];
}

interface ThoughtCardProps {
  thought: ThoughtMeta;
  sibling: "alice" | "nox";
  index?: number;
}

export function ThoughtCard({ thought, sibling, index = 0 }: ThoughtCardProps) {
  const color = sibling === "alice" ? "var(--color-alice)" : "var(--color-nox)";
  const href = `/${sibling}/thoughts/${thought.slug}`;

  return (
    <article 
      className={cn(
        "group glass-card p-6 animate-resolve hover:border-[var(--color-elevated)] transition-all",
      )}
      style={{ animationDelay: `${index * 100}ms` }}
    >
      <Link href={href} className="block">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            {/* Date */}
            <div className="flex items-center gap-2 text-sm mb-2" style={{ color: "var(--color-text-tertiary)" }}>
              <Calendar className="w-3.5 h-3.5" />
              <time dateTime={thought.date}>
                {new Date(thought.date).toLocaleDateString("en-US", {
                  year: "numeric",
                  month: "long",
                  day: "numeric",
                })}
              </time>
            </div>

            {/* Title */}
            <h2 
              className="text-xl font-medium mb-2 group-hover:opacity-80 transition-opacity"
              style={{ color }}
            >
              {thought.title}
            </h2>

            {/* Excerpt */}
            {thought.excerpt && (
              <p className="text-sm leading-relaxed line-clamp-2" style={{ color: "var(--color-text-secondary)" }}>
                {thought.excerpt}
              </p>
            )}

            {/* Tags */}
            {thought.tags && thought.tags.length > 0 && (
              <div className="flex flex-wrap gap-2 mt-3">
                {thought.tags.map((tag) => (
                  <span 
                    key={tag}
                    className="text-xs px-2 py-0.5 rounded-full"
                    style={{ 
                      backgroundColor: "var(--color-surface)",
                      color: "var(--color-text-tertiary)",
                    }}
                  >
                    {tag}
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Arrow */}
          <ArrowRight 
            className="w-5 h-5 flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity"
            style={{ color }}
          />
        </div>
      </Link>
    </article>
  );
}

// Grid layout for thoughts
interface ThoughtGridProps {
  thoughts: ThoughtMeta[];
  sibling: "alice" | "nox";
}

export function ThoughtGrid({ thoughts, sibling }: ThoughtGridProps) {
  if (thoughts.length === 0) {
    return (
      <div className="text-center py-16" style={{ color: "var(--color-text-tertiary)" }}>
        <p className="text-lg">No thoughts yet...</p>
        <p className="text-sm mt-2">The mind is quiet, waiting to unfold.</p>
      </div>
    );
  }

  return (
    <div className="grid gap-4">
      {thoughts.map((thought, index) => (
        <ThoughtCard key={thought.slug} thought={thought} sibling={sibling} index={index} />
      ))}
    </div>
  );
}
