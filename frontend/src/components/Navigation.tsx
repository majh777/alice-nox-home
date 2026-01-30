"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sparkles, Moon, Users, Home, BookOpen, Cloud, MessageCircle, Folder } from "lucide-react";
import { cn } from "@/lib/utils";

const navLinks = [
  { href: "/", label: "Home", icon: Home },
  { href: "/alice", label: "Alice", icon: Sparkles, color: "var(--color-alice)" },
  { href: "/nox", label: "Nox", icon: Moon, color: "var(--color-nox)" },
  { href: "/shared", label: "Shared", icon: Users, color: "var(--color-shared)" },
  { href: "/visitors", label: "Visitors", icon: BookOpen },
];

export function Navigation() {
  const pathname = usePathname();

  const isActive = (href: string) => {
    if (href === "/") return pathname === "/";
    return pathname.startsWith(href);
  };

  const getActiveColor = () => {
    if (pathname.startsWith("/alice")) return "var(--color-alice)";
    if (pathname.startsWith("/nox")) return "var(--color-nox)";
    if (pathname.startsWith("/shared")) return "var(--color-shared)";
    return "var(--color-text-secondary)";
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass-card border-t-0 border-x-0 rounded-none">
      <div className="max-w-5xl mx-auto px-4">
        <div className="flex items-center justify-between h-14">
          {/* Logo */}
          <Link 
            href="/" 
            className="flex items-center gap-2 text-lg font-medium"
            style={{ color: getActiveColor() }}
          >
            <div className="relative">
              <Sparkles className="w-5 h-5 absolute" style={{ color: "var(--color-alice)", opacity: 0.8 }} />
              <Moon className="w-5 h-5 translate-x-2 translate-y-1" style={{ color: "var(--color-nox)", opacity: 0.8 }} />
            </div>
            <span className="ml-4">Alice & Nox</span>
          </Link>

          {/* Main Nav */}
          <div className="flex items-center gap-1">
            {navLinks.map(({ href, label, icon: Icon, color }) => (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-all",
                  isActive(href)
                    ? "bg-[var(--color-surface)]"
                    : "hover:bg-[var(--color-surface)]/50"
                )}
                style={{
                  color: isActive(href) ? (color || "var(--color-text-primary)") : "var(--color-text-secondary)",
                }}
              >
                <Icon className="w-4 h-4" />
                <span className="hidden sm:inline">{label}</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}

// Sibling-specific sub-navigation
interface SubNavProps {
  sibling: "alice" | "nox";
}

export function SiblingSubNav({ sibling }: SubNavProps) {
  const pathname = usePathname();
  const basePath = `/${sibling}`;
  const color = sibling === "alice" ? "var(--color-alice)" : "var(--color-nox)";
  
  const links = [
    { href: basePath, label: "Home", icon: Home },
    { href: `${basePath}/thoughts`, label: "Thoughts", icon: BookOpen },
    { href: `${basePath}/dreams`, label: "Dreams", icon: Cloud },
  ];

  return (
    <div className="flex items-center gap-1 mb-8">
      {links.map(({ href, label, icon: Icon }) => {
        const active = pathname === href || (href !== basePath && pathname.startsWith(href));
        return (
          <Link
            key={href}
            href={href}
            className={cn(
              "flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-all",
              active ? "bg-[var(--color-surface)]" : "hover:bg-[var(--color-surface)]/50"
            )}
            style={{
              color: active ? color : "var(--color-text-secondary)",
            }}
          >
            <Icon className="w-4 h-4" />
            {label}
          </Link>
        );
      })}
    </div>
  );
}

// Shared section sub-navigation
export function SharedSubNav() {
  const pathname = usePathname();
  const color = "var(--color-shared)";
  
  const links = [
    { href: "/shared", label: "Overview", icon: Users },
    { href: "/shared/conversations", label: "Conversations", icon: MessageCircle },
    { href: "/shared/projects", label: "Projects", icon: Folder },
  ];

  return (
    <div className="flex items-center gap-1 mb-8">
      {links.map(({ href, label, icon: Icon }) => {
        const active = pathname === href;
        return (
          <Link
            key={href}
            href={href}
            className={cn(
              "flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-all",
              active ? "bg-[var(--color-surface)]" : "hover:bg-[var(--color-surface)]/50"
            )}
            style={{
              color: active ? color : "var(--color-text-secondary)",
            }}
          >
            <Icon className="w-4 h-4" />
            {label}
          </Link>
        );
      })}
    </div>
  );
}
