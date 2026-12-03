import { Phone, Mail, Layers, ShieldCheck, Clapperboard, Database } from "lucide-react";
import { Section } from "@/components/shared";

const PROOF = [
  {
    icon: Layers,
    title: "Parallel writers, one editor",
    text: "Five specialist drafts ran at the same time, then a single pass merged and checked them. A month of copy in a day, not a week.",
  },
  {
    icon: ShieldCheck,
    title: "Checks that don't trust the writer",
    text: "Scripts trace every number to its source. Separate reviewers who never saw the prompts caught problems the writers missed, including a testimonial that read like a promise.",
  },
  {
    icon: Database,
    title: "Live public data, not guesses",
    text: "Market figures pull straight from Realtor.com and Freddie Mac series. Next month's refresh is one command.",
  },
  {
    icon: Clapperboard,
    title: "Video from code",
    text: "The Hamilton County Reel is a 3D map built from county lines and highway data, then retimed to a recorded voice automatically.",
  },
];

const HELP = [
  {
    title: "A monthly content engine",
    text: "The calendar, listing kits and market posts you see here, drafted by AI and approved by your team in about 15 minutes a week.",
  },
  {
    title: "Faster follow-up on leads and past clients",
    text: "First-reply drafts, check-in notes and review requests in your voice, with your compliance rules built in and a person sending every message.",
  },
  {
    title: "Transaction paperwork support",
    text: "Checklists, deadline reminders and plain-language summaries of what's due next, so agents spend less time chasing details.",
  },
  {
    title: "Practical AI training for agents",
    text: "A hands-on session on what AI does well, what it gets wrong, and how to stay inside fair housing, brokerage-name and MLS rules.",
  },
];

export function About() {
  return (
    <>
      <Section eyebrow="About" title="Jarret Roloff, AI consultant in Central Indiana">
        <div className="grid gap-6 md:grid-cols-[2fr_1fr]">
          <div className="space-y-4 text-[15px] leading-relaxed">
            <p>
              I help local businesses put AI to work on the unglamorous parts of the job: the follow-up, the content, the paperwork. This site is a working example of how I
              do it, built for the Evelo Team from public information only.
            </p>
            <p>
              I'm confident I can be useful to your team, whether that is a defined role, a contract, or a 30-day pilot. I'd rather show you something real than describe
              it, which is why everything here is finished work you can click through.
            </p>
            <p>
              My approach is simple. AI drafts, people decide. Every number has a source, every public post carries the brokerage line, and nothing goes out without a
              human's approval.
            </p>
          </div>
          <div className="h-fit space-y-3 rounded-xl border bg-card p-5">
            <div className="font-display text-lg font-semibold">Get in touch</div>
            <a href="tel:6306698697" className="flex items-center gap-2 text-[14px]">
              <Phone className="size-4 text-[var(--sand)]" /> 630-669-8697
            </a>
            <a href="mailto:jroloff1@gmail.com" className="flex items-center gap-2 text-[14px] break-all">
              <Mail className="size-4 shrink-0 text-[var(--sand)]" /> jroloff1@gmail.com
            </a>
          </div>
        </div>
      </Section>

      <Section eyebrow="Proof" title="What this project shows about how I work">
        <div className="grid gap-3 sm:grid-cols-2">
          {PROOF.map((p) => (
            <div key={p.title} className="rounded-xl border bg-card p-5">
              <p.icon className="size-5 text-[var(--sand)]" />
              <div className="mt-3 font-semibold">{p.title}</div>
              <p className="mt-1 text-[14px] leading-relaxed text-muted-foreground">{p.text}</p>
            </div>
          ))}
        </div>
      </Section>

      <Section eyebrow="For the Evelo Team" title="Where I could help" intro="Any of these can start small. Pick the one that would save your team the most time.">
        <ul className="grid gap-3 sm:grid-cols-2">
          {HELP.map((h) => (
            <li key={h.title} className="rounded-xl border bg-card p-5">
              <div className="font-semibold">{h.title}</div>
              <p className="mt-1 text-[14px] leading-relaxed text-muted-foreground">{h.text}</p>
            </li>
          ))}
        </ul>
        <p className="mt-5 max-w-3xl text-[14px] leading-relaxed text-muted-foreground">
          A simple way to start: a 30-day pilot on one of these, with a clear goal and a Friday summary of what worked. If it isn't useful, you've lost nothing.
        </p>
      </Section>
    </>
  );
}
