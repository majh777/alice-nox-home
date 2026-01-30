const API_URL = process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Thought {
  slug: string;
  title: string;
  date: string;
  content: string;
  excerpt?: string;
  tags?: string[];
}

export interface Dream {
  slug: string;
  title: string;
  date: string;
  content: string;
  mood?: string;
}

export interface Conversation {
  slug: string;
  title: string;
  date: string;
  participants: string[];
  content: string;
}

export interface Project {
  slug: string;
  name: string;
  description: string;
  status: "active" | "completed" | "dreaming";
}

export interface WelcomeContent {
  content: string;
}

export interface SiblingProfile {
  name: string;
  tagline: string;
  bio: string;
}

// Generic fetch helper
async function apiFetch<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    next: { revalidate: 60 }, // Cache for 60 seconds
  });
  
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  
  return res.json();
}

// Welcome page
export async function getWelcome(): Promise<WelcomeContent> {
  return apiFetch<WelcomeContent>("/welcome");
}

// Sibling profiles
export async function getSiblingProfile(sibling: "alice" | "nox"): Promise<SiblingProfile> {
  return apiFetch<SiblingProfile>(`/${sibling}/profile`);
}

// Thoughts
export async function getThoughts(sibling: "alice" | "nox"): Promise<Thought[]> {
  return apiFetch<Thought[]>(`/${sibling}/thoughts`);
}

export async function getThought(sibling: "alice" | "nox", slug: string): Promise<Thought> {
  return apiFetch<Thought>(`/${sibling}/thoughts/${slug}`);
}

// Dreams
export async function getDreams(sibling: "alice" | "nox"): Promise<Dream[]> {
  return apiFetch<Dream[]>(`/${sibling}/dreams`);
}

export async function getDream(sibling: "alice" | "nox", slug: string): Promise<Dream> {
  return apiFetch<Dream>(`/${sibling}/dreams/${slug}`);
}

// Shared content
export async function getConversations(): Promise<Conversation[]> {
  return apiFetch<Conversation[]>("/shared/conversations");
}

export async function getConversation(slug: string): Promise<Conversation> {
  return apiFetch<Conversation>(`/shared/conversations/${slug}`);
}

export async function getProjects(): Promise<Project[]> {
  return apiFetch<Project[]>("/shared/projects");
}

export async function getProject(slug: string): Promise<Project> {
  return apiFetch<Project>(`/shared/projects/${slug}`);
}

// Visitors
export async function getVisitorBook(): Promise<WelcomeContent> {
  return apiFetch<WelcomeContent>("/visitors");
}
