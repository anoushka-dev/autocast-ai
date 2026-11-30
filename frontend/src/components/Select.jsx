
import { useId } from 'react'

export default function Select({
  label,
  value,
  onChange,
  options = [],
  placeholder,
}) {
  const id = useId()

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>

      <select
        id={id}
        value={value ?? ''}
        onChange={(e) => onChange(e.target.value)}
      >
        {placeholder && (
          <option value="">{placeholder}</option>
        )}

        {options.map((option) => {
          const val =
            typeof option === 'string'
              ? option
              : String(option.value)

          const lab =
            typeof option === 'string'
              ? option
              : option.label

          return (
            <option key={val} value={val}>
              {lab}
            </option>
          )
        })}
      </select>
    </div>
  )
}
