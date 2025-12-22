import { useMemo } from 'react'
import { Match } from '@/lib/api'
import KnockoutMatchCard from './KnockoutMatchCard'

interface KnockoutBracketProps {
  championshipId: string
  matches: Match[]
  canManage: boolean
}

// Stage order for bracket layout (from outside to center)
const STAGE_ORDER = [
  'ROUND_OF_16',
  'QUARTER_FINALS',
  'SEMI_FINALS',
  'FINAL',
] as const

// Stage display names
const STAGE_NAMES: Record<string, string> = {
  'ROUND_OF_16': 'Oitavas de Final',
  'QUARTER_FINALS': 'Quartas de Final',
  'SEMI_FINALS': 'Semi Final',
  'FINAL': 'Final',
  'THIRD_PLACE': 'Disputa de 3º Lugar',
}

// Empty Final Placeholder Component
function EmptyFinalCard() {
  return (
    <div className="bg-white dark:bg-gray-800 border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-5 min-w-[320px] opacity-60">
      <div className="text-center mb-4">
        <span className="text-xs text-gray-400 dark:text-gray-500">
          Partida Final
        </span>
      </div>
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 flex-1 min-w-0">
            <div className="w-10 h-10 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center flex-shrink-0">
              <span className="text-xs font-bold text-gray-400 dark:text-gray-500">--</span>
            </div>
            <div className="min-w-0 flex-1">
              <div className="font-semibold text-sm text-gray-400 dark:text-gray-500">
                Aguardando...
              </div>
            </div>
          </div>
        </div>
        <div className="border-t border-gray-200 dark:border-gray-700"></div>
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 flex-1 min-w-0">
            <div className="w-10 h-10 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center flex-shrink-0">
              <span className="text-xs font-bold text-gray-400 dark:text-gray-500">--</span>
            </div>
            <div className="min-w-0 flex-1">
              <div className="font-semibold text-sm text-gray-400 dark:text-gray-500">
                Aguardando...
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function KnockoutBracket({
  championshipId,
  matches,
  canManage,
}: KnockoutBracketProps) {
  // Group matches by stage
  const matchesByStage = useMemo(() => {
    const grouped: Record<string, Match[]> = {}
    
    matches.forEach((match) => {
      const stage = match.stage || 'UNKNOWN'
      if (!grouped[stage]) {
        grouped[stage] = []
      }
      grouped[stage].push(match)
    })

    // Sort matches within each stage by match_number
    Object.keys(grouped).forEach((stage) => {
      grouped[stage].sort((a, b) => a.match_number - b.match_number)
    })

    return grouped
  }, [matches])

  // Separate third place match if exists
  const thirdPlaceMatches = matches.filter(
    (m) => m.stage === 'THIRD_PLACE' || m.round?.includes('3') || m.round?.includes('Terceiro')
  )
  
  // Get main stages (excluding third place)
  const mainStages = STAGE_ORDER.filter(
    (stage) => matchesByStage[stage]?.length > 0
  )

  // Check if final exists
  const hasFinal = matchesByStage['FINAL']?.length > 0
  const hasSemiFinals = matchesByStage['SEMI_FINALS']?.length > 0

  // Split matches into left and right brackets
  const getBracketSide = (stage: string, matchIndex: number, totalMatches: number) => {
    // For ROUND_OF_16 and QUARTER_FINALS, split evenly between left and right
    if (stage === 'ROUND_OF_16' || stage === 'QUARTER_FINALS') {
      return matchIndex < totalMatches / 2 ? 'left' : 'right'
    }
    // For SEMI_FINALS, split evenly
    if (stage === 'SEMI_FINALS') {
      return matchIndex < totalMatches / 2 ? 'left' : 'right'
    }
    // FINAL goes to center
    return 'center'
  }

  // Organize matches by bracket side
  const leftBracket: Record<string, Match[]> = {}
  const rightBracket: Record<string, Match[]> = {}
  const centerMatches: Match[] = []

  mainStages.forEach((stage) => {
    const stageMatches = matchesByStage[stage] || []
    
    if (stage === 'FINAL') {
      centerMatches.push(...stageMatches)
    } else {
      stageMatches.forEach((match, idx) => {
        const side = getBracketSide(stage, idx, stageMatches.length)
        if (side === 'left') {
          if (!leftBracket[stage]) leftBracket[stage] = []
          leftBracket[stage].push(match)
        } else {
          if (!rightBracket[stage]) rightBracket[stage] = []
          rightBracket[stage].push(match)
        }
      })
    }
  })

  // Get left and right semi-final matches for connection lines
  const leftSemiFinal = leftBracket['SEMI_FINALS']?.[0]
  const rightSemiFinal = rightBracket['SEMI_FINALS']?.[0]

  return (
    <div className="bg-green-600 rounded-xl p-8 min-h-[600px] shadow-lg">
      {/* Title */}
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-white">
          Chave de Mata-Mata
        </h2>
      </div>

      {/* Bracket Container */}
      <div className="relative">
        {/* Main Bracket - Converging Layout */}
        <div className="flex items-start justify-between gap-8 overflow-x-auto pb-8 relative">
          {/* Left Bracket */}
          <div className="flex items-start gap-8 flex-shrink-0 relative">
            {mainStages
              .filter((stage) => stage !== 'FINAL' && leftBracket[stage]?.length > 0)
              .map((stage, stageIdx, stages) => {
                const isLastLeftStage = stageIdx === stages.length - 1
                const nextStage = STAGE_ORDER[STAGE_ORDER.indexOf(stage as any) + 1]
                
                return (
                  <div
                    key={`left-${stage}`}
                    className="flex flex-col items-center flex-shrink-0 relative"
                  >
                    {/* Connector Lines - Horizontal line to next stage */}
                    {isLastLeftStage && (
                      <div className="absolute top-1/2 right-0 w-8 h-0.5 bg-white/40 transform translate-x-full z-0" />
                    )}
                    
                    {/* Stage Title */}
                    <h3 className="text-lg font-semibold text-white mb-4 text-center whitespace-nowrap relative z-10">
                      {STAGE_NAMES[stage] || stage}
                    </h3>

                    {/* Matches */}
                    <div className="space-y-4 relative z-10">
                      {leftBracket[stage].map((match, matchIdx) => {
                        const isLastMatch = matchIdx === leftBracket[stage].length - 1
                        const needsConnector = isLastLeftStage
                        
                        return (
                          <div key={match.id} className="relative">
                            {/* Horizontal connector line to final (only for last stage) */}
                            {needsConnector && (
                              <div className="absolute top-1/2 right-0 w-8 h-0.5 bg-white/40 transform translate-x-full z-0" />
                            )}
                            
                            {/* Vertical connector line between matches */}
                            {!isLastMatch && (
                              <div className="absolute top-full left-1/2 w-0.5 h-4 bg-white/40 transform -translate-x-1/2 z-0" />
                            )}
                            
                            <KnockoutMatchCard
                              match={match}
                              championshipId={championshipId}
                              canManage={canManage}
                            />
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )
              })}
          </div>

          {/* Center - Final */}
          <div className="flex flex-col items-center flex-shrink-0 mx-8 relative z-10">
            {/* Connector lines from left and right semi-finals */}
            {hasSemiFinals && (
              <>
                {/* Left connector - horizontal line */}
                <div className="absolute left-0 top-1/2 w-8 h-0.5 bg-white/40 transform -translate-x-full z-0" />
                {/* Right connector - horizontal line */}
                <div className="absolute right-0 top-1/2 w-8 h-0.5 bg-white/40 transform translate-x-full z-0" />
              </>
            )}
            
            <h3 className="text-lg font-semibold text-white mb-4 text-center">
              {STAGE_NAMES['FINAL']}
            </h3>
            <div className="space-y-4 relative">
              {hasFinal ? (
                centerMatches.map((match) => (
                  <KnockoutMatchCard
                    key={match.id}
                    match={match}
                    championshipId={championshipId}
                    canManage={canManage}
                  />
                ))
              ) : (
                <EmptyFinalCard />
              )}
            </div>
          </div>

          {/* Right Bracket */}
          <div className="flex items-start gap-8 flex-shrink-0 relative">
            {mainStages
              .filter((stage) => stage !== 'FINAL' && rightBracket[stage]?.length > 0)
              .reverse() // Reverse to show from outside to inside
              .map((stage, stageIdx, stages) => {
                const isLastRightStage = stageIdx === stages.length - 1
                
                return (
                  <div
                    key={`right-${stage}`}
                    className="flex flex-col items-center flex-shrink-0 relative"
                  >
                    {/* Connector Lines - Horizontal line to next stage */}
                    {isLastRightStage && (
                      <div className="absolute top-1/2 left-0 w-8 h-0.5 bg-white/40 transform -translate-x-full z-0" />
                    )}
                    
                    {/* Stage Title */}
                    <h3 className="text-lg font-semibold text-white mb-4 text-center whitespace-nowrap relative z-10">
                      {STAGE_NAMES[stage] || stage}
                    </h3>

                    {/* Matches */}
                    <div className="space-y-4 relative z-10">
                      {rightBracket[stage].map((match, matchIdx) => {
                        const isLastMatch = matchIdx === rightBracket[stage].length - 1
                        const needsConnector = isLastRightStage
                        
                        return (
                          <div key={match.id} className="relative">
                            {/* Horizontal connector line to final (only for last stage) */}
                            {needsConnector && (
                              <div className="absolute top-1/2 left-0 w-8 h-0.5 bg-white/40 transform -translate-x-full z-0" />
                            )}
                            
                            {/* Vertical connector line between matches */}
                            {!isLastMatch && (
                              <div className="absolute top-full left-1/2 w-0.5 h-4 bg-white/40 transform -translate-x-1/2 z-0" />
                            )}
                            
                            <KnockoutMatchCard
                              match={match}
                              championshipId={championshipId}
                              canManage={canManage}
                            />
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )
              })}
          </div>
        </div>

        {/* Third Place Match - Below Final */}
        {thirdPlaceMatches.length > 0 && (
          <div className="flex justify-center mt-8 pt-8 border-t-2 border-white/20">
            <div className="flex flex-col items-center">
              <h3 className="text-lg font-semibold text-white mb-4 text-center">
                {STAGE_NAMES['THIRD_PLACE']}
              </h3>
              <div className="space-y-4">
                {thirdPlaceMatches.map((match) => (
                  <KnockoutMatchCard
                    key={match.id}
                    match={match}
                    championshipId={championshipId}
                    canManage={canManage}
                  />
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
