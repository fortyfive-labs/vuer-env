import { BadgeCheck } from 'lucide-react'
import { useId, type ReactNode } from 'react'

export function E2EPass({ children }: { children: ReactNode }) {
  const id = useId()
  return (
    <>
      <button type="button" className="e2e-pass-badge" popoverTarget={id}>
        <BadgeCheck size={14} aria-hidden="true" />
        E2E passed
      </button>
      <span id={id} popover="auto" className="e2e-pass-popover">{children}</span>
    </>
  )
}
