import React, { useEffect, useMemo, useState } from 'react';
import { BriefcaseBusiness, Gauge, LogOut, MailCheck, Search, Send, UserRound } from 'lucide-react';
import { api } from './services/api';
import './styles.css';

type Job = {
  id: number;
  title: string;
  company_name: string;
  location: string | null;
  salary: string | null;
  skills_required: string | null;
  apply_link: string;
};

type Stats = {
  total_jobs_found: number;
  applications_sent: number;
  response_rate: number;
  average_match_percentage: number;
  interview_count: number;
  tracked_applications: number;
};

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [email, setEmail] = useState('demo@example.com');
  const [password, setPassword] = useState('password123');
  const [jobs, setJobs] = useState<Job[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [message, setMessage] = useState('');

  const authedApi = useMemo(() => api(token), [token]);

  useEffect(() => {
    if (token) {
      refresh();
    }
  }, [token]);

  async function refresh() {
    const [jobsResponse, statsResponse] = await Promise.all([
      authedApi.getJobs(),
      authedApi.getStats().catch(() => null),
    ]);
    setJobs(jobsResponse);
    setStats(statsResponse);
  }

  async function signup() {
    const response = await api('').signup(email, password);
    localStorage.setItem('token', response.access_token);
    setToken(response.access_token);
  }

  async function login() {
    const response = await api('').login(email, password);
    localStorage.setItem('token', response.access_token);
    setToken(response.access_token);
  }

  async function searchJobs() {
    setMessage('Searching jobs...');
    const response = await authedApi.searchJobs();
    setJobs(response);
    setMessage(`Found ${response.length} jobs.`);
    await refresh();
  }

  async function analyze(jobId: number) {
    const result = await authedApi.analyzeJob(jobId);
    setMessage(`Match: ${result.skill_match_percentage}% | ATS: ${result.ats_score}%`);
    await refresh();
  }

  async function tailor(jobId: number) {
    const result = await authedApi.tailorJob(jobId);
    setMessage(`Generated tailored resume and cover letter #${result.id}.`);
  }

  if (!token) {
    return (
      <main className="min-h-screen bg-zinc-950 text-zinc-100">
        <section className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-6">
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-semibold tracking-normal">Job Automation Console</h1>
              <p className="mt-2 text-sm text-zinc-400">Sign in to search, rank, tailor, and track applications.</p>
            </div>
            <div className="space-y-3 rounded-lg border border-zinc-800 bg-zinc-900 p-4">
              <input className="input" value={email} onChange={(event) => setEmail(event.target.value)} />
              <input className="input" type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
              <div className="grid grid-cols-2 gap-3">
                <button className="button-primary" onClick={login}>Login</button>
                <button className="button-secondary" onClick={signup}>Signup</button>
              </div>
            </div>
          </div>
        </section>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-zinc-950 text-zinc-100">
      <header className="border-b border-zinc-800 bg-zinc-950/90">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <BriefcaseBusiness className="h-6 w-6 text-emerald-400" />
            <span className="font-semibold">Job Automation Console</span>
          </div>
          <button className="icon-button" onClick={() => { localStorage.removeItem('token'); setToken(''); }} title="Logout">
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal">Application Pipeline</h1>
            <p className="text-sm text-zinc-400">{message || 'Search jobs, analyze matches, and generate tailored documents.'}</p>
          </div>
          <button className="button-primary flex items-center gap-2" onClick={searchJobs}>
            <Search className="h-4 w-4" /> Search Jobs
          </button>
        </div>

        <div className="mb-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <Stat icon={<BriefcaseBusiness />} label="Jobs" value={stats?.total_jobs_found ?? jobs.length} />
          <Stat icon={<Send />} label="Applied" value={stats?.applications_sent ?? 0} />
          <Stat icon={<MailCheck />} label="Responses" value={`${stats?.response_rate ?? 0}%`} />
          <Stat icon={<Gauge />} label="Avg Match" value={`${stats?.average_match_percentage ?? 0}%`} />
          <Stat icon={<UserRound />} label="Interviews" value={stats?.interview_count ?? 0} />
        </div>

        <div className="overflow-hidden rounded-lg border border-zinc-800">
          <table className="w-full border-collapse text-left text-sm">
            <thead className="bg-zinc-900 text-zinc-300">
              <tr>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Company</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Skills</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((job) => (
                <tr className="border-t border-zinc-800" key={job.id}>
                  <td className="px-4 py-3 font-medium">{job.title}</td>
                  <td className="px-4 py-3 text-zinc-300">{job.company_name}</td>
                  <td className="px-4 py-3 text-zinc-400">{job.location || 'Remote'}</td>
                  <td className="max-w-md px-4 py-3 text-zinc-400">{job.skills_required}</td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button className="button-secondary" onClick={() => analyze(job.id)}>Analyze</button>
                      <button className="button-secondary" onClick={() => tailor(job.id)}>Tailor</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}

function Stat({ icon, label, value }: { icon: React.ReactNode; label: string; value: string | number }) {
  return (
    <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-4">
      <div className="mb-3 text-emerald-400">{icon}</div>
      <div className="text-2xl font-semibold">{value}</div>
      <div className="text-sm text-zinc-400">{label}</div>
    </div>
  );
}

