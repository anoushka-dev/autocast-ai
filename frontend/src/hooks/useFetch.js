
import { useEffect, useState, useCallback } from 'react'

export function useFetch(fn, deps = [], options = {}) {
  const { skip = false } = options

  const [result, setResult] = useState({
    key: null,
    data: null,
    error: null,
  })

  const [tick, setTick] = useState(0)

  const refetch = useCallback(() => {
    setTick((current) => current + 1)
  }, [])

  const requestKey = JSON.stringify([deps, tick, skip])

  useEffect(() => {
    if (skip) return

    let cancelled = false

    Promise.resolve()
      .then(() => fn())
      .then((data) => {
        if (!cancelled) {
          setResult({
            key: requestKey,
            data,
            error: null,
          })
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setResult({
            key: requestKey,
            data: null,
            error: err.message || 'Request failed',
          })
        }
      })

    return () => {
      cancelled = true
    }
  }, [requestKey, skip])

  const isCurrentRequest = result.key === requestKey

  return {
    data: skip || !isCurrentRequest ? null : result.data,
    loading: !skip && !isCurrentRequest,
    error: isCurrentRequest ? result.error : null,
    refetch,
  }
}
