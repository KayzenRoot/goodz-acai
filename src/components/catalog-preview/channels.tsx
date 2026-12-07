import type { ChannelId, ProductCategory } from '../../domain/contracts'

type SimulatedChannel = { id: ChannelId; label: string }

export function PreviewChannelSelection({ sku, options, selectedId, returnCategory }: {
  sku: string
  returnCategory?: ProductCategory
  options: readonly SimulatedChannel[]
  selectedId: string | null
}) {
  const selected = options.find(({ id }) => id === selectedId)
  if (options.length === 0) return <p>Nenhum canal disponível para simulação.</p>

  return (
    <section aria-labelledby="simulated-channels">
      <h2 id="simulated-channels">Simular escolha de canal</h2>
      <p>Esta etapa usa opções de teste. Nenhum pedido será enviado.</p>
      {selectedId !== null && !selected && (
        <p id="canal-confirmado" tabIndex={-1}>Canal indisponível para simulação.</p>
      )}
      <form method="get" action="#canal-confirmado">
        <input type="hidden" name="volume" value={sku} />
        {returnCategory && <input type="hidden" name="categoria" value={returnCategory} />}
        <fieldset>
          <legend>Escolha um canal de teste</legend>
          {options.map(({ id, label }) => (
            <label key={id}>
              <input type="radio" name="canal" value={id} required defaultChecked={selected?.id === id} />
              {label}
            </label>
          ))}
          <button type="submit">Confirmar simulação</button>
        </fieldset>
      </form>
      {selected && <p id="canal-confirmado" className="confirmation" tabIndex={-1}>Canal simulado: <strong>{selected.label}</strong></p>}
    </section>
  )
}
