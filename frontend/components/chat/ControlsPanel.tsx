import React from 'react'
import { motion } from 'framer-motion'
import {
  Sliders,
  Cpu,
  Zap,
  BrainCircuit,
  ChevronRight,
  ChevronLeft,
} from 'lucide-react'
interface ControlsPanelProps {
  model: string
  setModel: (model: string) => void
  temperature: number
  setTemperature: (val: number) => void
  topP: number
  setTopP: (val: number) => void
  topK: number
  setTopK: (val: number) => void
  thinkingMode: boolean
  setThinkingMode: (val: boolean) => void
  isOpen: boolean
  toggleOpen: () => void
}
export function ControlsPanel({
  model,
  setModel,
  temperature,
  setTemperature,
  topP,
  setTopP,
  topK,
  setTopK,
  thinkingMode,
  setThinkingMode,
  isOpen,
  toggleOpen,
}: ControlsPanelProps) {
  return (
    <motion.div
      initial={false}
      animate={{
        width: isOpen ? 320 : 0,
      }}
      className="h-full bg-white border-l border-slate-200 flex flex-col overflow-hidden relative"
    >
      <div className="w-[320px] h-full flex flex-col">
        {/* Header */}
        <div className="p-5 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
          <div className="flex items-center gap-2 text-slate-800">
            <Sliders size={18} />
            <h2 className="font-semibold">Configuration</h2>
          </div>
          <button
            onClick={toggleOpen}
            className="text-slate-400 hover:text-slate-600"
          >
            <ChevronRight size={20} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 space-y-8">
          {/* Model Selection */}
          <section className="space-y-3">
            <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
              <Cpu size={16} className="text-[#5b42dc]" />
              <h3>Model Provider</h3>
            </div>
            <select
              value={model}
              onChange={(e) => setModel(e.target.value)}
              className="w-full p-2.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-700 focus:ring-2 focus:ring-[#5b42dc]/20 focus:border-[#5b42dc] outline-none transition-all"
            >
              <optgroup label="OpenAI">
                <option value="gpt-4o">GPT-4o</option>
                <option value="gpt-4o-mini">GPT-4o Mini</option>
                <option value="gpt-4-turbo">GPT-4 Turbo</option>
                <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
              </optgroup>
              <optgroup label="Anthropic">
                <option value="claude-sonnet-4-20250514">Claude Sonnet 4</option>
                <option value="claude-3-5-sonnet-20241022">Claude 3.5 Sonnet</option>
                <option value="claude-3-haiku-20240307">Claude 3 Haiku</option>
              </optgroup>
              <optgroup label="HuggingFace / Open Source">
                <option value="openai/gpt-oss-120b:fireworks-ai">GPT-OSS-120B (Fireworks)</option>
                <option value="meta-llama/Meta-Llama-3-8B-Instruct">Llama 3 8B Instruct</option>
                <option value="tiiuae/falcon-7b-instruct">Falcon 7B Instruct</option>
              </optgroup>
            </select>
          </section>

          {/* Parameters */}
          <section className="space-y-6">
            <div className="flex items-center gap-2 text-sm font-medium text-slate-700 border-b border-slate-100 pb-2">
              <Zap size={16} className="text-[#5b42dc]" />
              <h3>Parameters</h3>
            </div>

            {/* Temperature */}
            <div className="space-y-3">
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Temperature</span>
                <span className="font-mono text-slate-700">
                  {temperature.toFixed(2)}
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={temperature}
                onChange={(e) => setTemperature(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-[#5b42dc]"
              />
              <p className="text-[10px] text-slate-400 leading-tight">
                Higher values make output more random, lower values more
                deterministic.
              </p>
            </div>

            {/* Top P */}
            <div className="space-y-3">
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Top P</span>
                <span className="font-mono text-slate-700">
                  {topP.toFixed(2)}
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={topP}
                onChange={(e) => setTopP(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-[#5b42dc]"
              />
            </div>

            {/* Top K */}
            <div className="space-y-3">
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Top K</span>
                <span className="font-mono text-slate-700">{topK}</span>
              </div>
              <input
                type="range"
                min={1}
                max={200}
                step={1}
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-[#5b42dc]"
              />
            </div>
          </section>

          {/* Advanced */}
          <section className="space-y-4">
            <div className="flex items-center gap-2 text-sm font-medium text-slate-700 border-b border-slate-100 pb-2">
              <BrainCircuit size={16} className="text-[#5b42dc]" />
              <h3>Advanced</h3>
            </div>

            <label className="flex items-center justify-between cursor-pointer group">
              <span className="text-sm text-slate-600 group-hover:text-slate-900">
                Thinking Mode
              </span>
              <div className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={thinkingMode}
                  onChange={() => setThinkingMode(!thinkingMode)}
                  className="sr-only peer"
                />
                <div className="w-9 h-5 bg-slate-200 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-[#5b42dc]/30 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-[#5b42dc]"></div>
              </div>
            </label>
            <p className="text-[10px] text-slate-400 leading-tight">
              Enables internal chain-of-thought processing before answering.
            </p>
          </section>
        </div>
      </div>
    </motion.div>
  )
}
