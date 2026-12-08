# ResumeForge AI — Product Requirements Document
**Competition:** Build with Gemini XPRIZE | **Category:** Professional Services Access  
**Deadline:** August 17, 2026 | **Builder:** Janmejay Kumar Singh

---

## 1. What We're Building

A Gemini-powered web app that generates ATS-optimized resumes and cover letters for Indian college students applying for internships. Users fill in their details, paste a job description, and get a polished, role-specific resume in under 60 seconds. They pay once per download.

**One-line pitch:** "Your first internship resume, written by AI, in 60 seconds — for ₹49."

---

## 2. The Problem

Indian college students (BCA, B.Tech, BBA, MBA) apply for internships but:
- Don't know how to tailor a resume for each role
- Don't understand ATS (Applicant Tracking Systems)
- Can't afford ₹500–2000 resume writing services
- Generic templates don't highlight their actual skills well

**Your insight:** You've built your own resume and a friend's (Vibhav's). You know exactly what's missing.

---

## 3. Target Users

**Primary:** BCA / B.Tech / BBA students at tier-2/3 Indian colleges applying for their first internship  
**Secondary:** Final-year students applying for entry-level jobs  
**Channel:** WhatsApp groups, college Discord servers, Odyssey club network, LNCT peers

---

## 4. Competition Requirements Mapping

| Requirement | How ResumeForge Meets It |
|---|---|
| Use Gemini API | Gemini generates resume content + cover letter |
| Use Google Cloud product | Gemini API is a Google Cloud product ✓ |
| AI-native operations | AI writes, formats, and scores every resume |
| Real revenue | ₹49 per download via Razorpay / UPI |
| Real users | LNCT + Odyssey network = 20–50 users in days |
| Professional Services Access | Resume writing = professional guidance for students |

---

## 5. Core Features (MVP — Build in Week 1)

### Feature 1: Smart Intake Form
- Student fills: Name, College, Branch, Year, Skills, Projects (2), Internships (if any), Achievements
- Paste job description (JD) from Internshala / LinkedIn
- Role type selector: Tech / Marketing / Finance / HR / Design

### Feature 2: Gemini Resume Generator
- Sends student data + JD to Gemini API
- Gemini returns structured resume content tailored to that JD
- Highlights keywords from JD in the resume (ATS optimization)
- Output: clean, single-page resume

### Feature 3: Cover Letter Generator
- One-click after resume generation
- Gemini writes a 3-paragraph cover letter using the same JD + student data
- Tone: professional but warm, not robotic

### Feature 4: Resume Score + Tips
- Gemini gives the resume a score out of 100
- Shows 3 specific improvement tips
- "Your resume is missing: Quantified achievements, Tech stack keywords, Action verbs"

### Feature 5: Pay to Download
- Preview is blurred/watermarked
- ₹49 unlocks PDF download
- Payment via Razorpay (easy Indian UPI integration)
- On payment success → generate clean PDF → trigger download

---

## 6. What's NOT in MVP (save for later)

- User accounts / login (not needed for MVP)
- Resume history / saved resumes
- LinkedIn import
- Multiple resume templates
- Bulk generation

---

## 7. Tech Stack

| Layer | Tech | Why |
|---|---|---|
| Frontend | HTML + Tailwind CSS + Vanilla JS | Fast to build, easy to deploy |
| Backend | Python + FastAPI | You know this, Gemini SDK is Python-first |
| AI | Gemini 1.5 Flash (gemini-1.5-flash) | Fast, cheap, good for structured output |
| PDF | WeasyPrint or pdfkit | Clean PDF from HTML template |
| Payments | Razorpay | Indian UPI/cards, instant setup |
| Hosting | Render.com (free tier) or Railway | Deploy in minutes |
| Domain | Freenom / Hostinger (~₹99) | Optional but looks real |

---

## 8. Gemini Prompt Architecture

### Resume Generation Prompt
```
You are a professional resume writer specializing in Indian college student internship applications.

Student Profile:
- Name: {name}
- College: {college}, {branch}, Year {year}
- Skills: {skills}
- Projects: {project1}, {project2}
- Achievements: {achievements}

Target Job Description:
{job_description}

Task:
Generate a single-page, ATS-optimized resume for this student targeting the above job.
Rules:
1. Use keywords directly from the JD
2. Write 3-4 bullet points per project using the STAR format
3. Quantify achievements where possible (even estimated numbers are fine)
4. Use strong action verbs: Built, Designed, Reduced, Increased, Implemented
5. Keep it to 1 page

Return as JSON with keys: summary, education, skills, projects, achievements
```

### Cover Letter Prompt
```
Write a professional but warm 3-paragraph cover letter for a college student.
Student: {name} from {college}, {branch}
Applying for: {role} at {company_if_available}
Their strongest asset: {top_skill}
JD summary: {jd_first_200_chars}

Paragraph 1: Why this role excites them (specific to JD)
Paragraph 2: Their strongest relevant project/skill
Paragraph 3: Confidence close, mention availability

Keep it under 200 words. No clichés like "I am writing to express my interest."
```

### Resume Score Prompt
```
Score this resume against the job description on a scale of 0-100.
Resume: {resume_text}
JD: {job_description}

Return JSON:
{
  "score": 74,
  "missing_keywords": ["Docker", "REST APIs"],
  "strengths": ["Good project descriptions", "Relevant skills listed"],
  "improvements": ["Add quantified results", "Include GPA if above 7.5", "Add a summary line"]
}
```

---

## 9. User Flow

```
Landing Page
    ↓
Fill intake form (name, skills, projects, paste JD)
    ↓
Click "Generate My Resume"
    ↓
[Gemini API call — ~5 seconds]
    ↓
Show: Resume Preview (blurred) + Score + 3 Tips + Cover Letter toggle
    ↓
"Download Full Resume — ₹49" button
    ↓
Razorpay payment modal
    ↓
Payment success → PDF generated → Auto download
    ↓
WhatsApp share button: "Share ResumeForge with your classmates"
```

---

## 10. Revenue Model

| Tier | Price | What they get |
|---|---|---|
| Free | ₹0 | Resume preview (blurred), score, tips |
| Download | ₹49 | Full PDF resume + cover letter |
| Bundle (future) | ₹99 | 5 resume downloads (different JDs) |

**Revenue target for competition:** 20 paying users × ₹49 = ₹980 (~$12)  
That's real, honest, verifiable revenue. Small but legitimate.

---

## 11. Build Timeline (23 Days)

| Days | What to Build |
|---|---|
| Day 1–2 | FastAPI backend + Gemini integration working locally |
| Day 3–4 | Frontend form + resume preview UI |
| Day 5 | PDF generation working |
| Day 6 | Razorpay payment integration |
| Day 7 | Deploy on Render, test end-to-end |
| Day 8–10 | Polish UI, fix bugs, test with 3 real friends |
| Day 11–15 | Launch to Odyssey network + LNCT WhatsApp groups |
| Day 16–20 | Collect testimonials, track revenue, gather logs |
| Day 21–23 | Write submission narrative, record 3-min demo video, submit |

---

## 12. What to Submit to XPRIZE

### GitHub Repo
- Share with testing@devpost.com and judging@hacker.fund
- Include README with setup instructions
- Include sample .env.example (never commit real keys)

### 3-Minute Video Script (outline)
1. Open: "Indian college students struggle to get internships — not because they lack skills, but because their resumes don't show it."
2. Demo: Fill the form live, paste a real JD from Internshala
3. Show: Resume generating in real time
4. Show: Score + tips panel
5. Show: Payment → PDF download
6. Close: Show Razorpay dashboard with real transactions

### Written Narrative (500–1000 words) — cover:
- Problem: resume gap for tier-2 college students in India
- How AI runs the business: Gemini writes every resume, no human involved
- Who uses it: real LNCT students and Odyssey club members
- Revenue: show honest numbers
- What humans do vs AI: you built and maintain it, AI does the work

### Revenue Evidence
- Razorpay dashboard screenshot
- Export of transactions
- P&L: Revenue (₹X) - Costs (Render hosting ~₹0, Gemini API ~₹50-100) = Profit

### User Evidence
- Names + email/phone of paying users (get their permission first)
- WhatsApp screenshots of people saying it helped
- Any testimonials

---

## 13. Competitive Advantage for Judges

- **India-specific:** Built for Indian students, Indian job boards (Internshala), Indian payment (UPI)
- **Truly AI-native:** No human writes anything — Gemini does 100% of content
- **Real pain, real users:** Builder is a BCA student who lived this problem
- **Honest and small:** A ₹49 product with 20 real users beats a fake ₹10,000 product

---

## 14. Risk Register

| Risk | Mitigation |
|---|---|
| Gemini API costs run high | Use gemini-1.5-flash (cheapest), add rate limiting |
| No paying users | Push hard through Odyssey + personal WhatsApp groups day 8 onwards |
| PDF looks bad | Use a clean HTML template, test on multiple devices |
| Razorpay setup takes time | Start integration on Day 6, use test mode first |
| Competition disqualifies for small revenue | Rules say "real revenue" — even ₹49 qualifies, be honest about it |
