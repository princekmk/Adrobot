
import { useEffect, useMemo, useState } from 'react'
import { X, Search, LoaderCircle, Check } from 'lucide-react'
import { campaignsApi, referencesApi } from '../api'

function CampaignModal({ onClose, onCreated }) {
  const [references, setReferences] = useState({
    domains: [],
    groups: [],
    sources: [],
    offers: [],
  })

  const [form, setForm] = useState({
    name: '',
    geo: 'DE',
    domain_id: '',
    group_id: '',
    traffic_source_id: '',
    offerIds: [],
  })

  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadReferences() {
      try {
        const [domains, groups, sources, offers] = await Promise.all([
          referencesApi.getDomains(),
          referencesApi.getGroups(),
          referencesApi.getTrafficSources(),
          referencesApi.getOffers(),
        ])

        const activeDomains = domains.data.filter(
          (item) => item.state === 'active'
        )
        const activeGroups = groups.data
        const activeSources = sources.data.filter(
          (item) => item.state === 'active'
        )

        setReferences({
          domains: activeDomains,
          groups: activeGroups,
          sources: activeSources,
          offers: offers.data,
        })

        setForm((previous) => ({
          ...previous,
          domain_id: String(activeDomains[0]?.id || ''),
          group_id: String(activeGroups[0]?.id || ''),
          traffic_source_id: String(activeSources[0]?.id || ''),
        }))
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          'Не удалось загрузить справочники Keitaro'
        )
      } finally {
        setLoading(false)
      }
    }

    loadReferences()
  }, [])

  const availableOffers = useMemo(() => {
    return references.offers.filter((offer) => {
      const matchesGeo = offer.country?.includes(form.geo)
      const matchesState = offer.state === 'active'
      const matchesSearch = offer.name
        .toLowerCase()
        .includes(search.toLowerCase())

      return matchesGeo && matchesState && matchesSearch
    })
  }, [references.offers, form.geo, search])

  function updateField(field, value) {
    setForm((previous) => ({
      ...previous,
      [field]: value,
      ...(field === 'geo' ? { offerIds: [] } : {}),
    }))
  }

  function toggleOffer(id) {
    setForm((previous) => ({
      ...previous,
      offerIds: previous.offerIds.includes(id)
        ? previous.offerIds.filter((item) => item !== id)
        : [...previous.offerIds, id],
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (!form.name.trim()) {
      setError('Введите название кампании')
      return
    }

    if (!form.offerIds.length) {
      setError('Выберите хотя бы один оффер')
      return
    }

    try {
      setSaving(true)

      const domain = references.domains.find(
        (item) => item.id === Number(form.domain_id)
      )
      const group = references.groups.find(
        (item) => item.id === Number(form.group_id)
      )
      const source = references.sources.find(
        (item) => item.id === Number(form.traffic_source_id)
      )

      await campaignsApi.create({
        name: form.name.trim(),
        geo: form.geo,
        domain: domain.name,
        domain_id: domain.id,
        group: group.name,
        group_id: group.id,
        traffic_source: source.name,
        traffic_source_id: source.id,
        keitaro_offer_ids: form.offerIds,
      })

      onCreated()
      onClose()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Не удалось создать кампанию'
      )
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="modal-overlay">
        <div className="campaign-modal">
          <LoaderCircle className="spin" size={28} />
          <p>Загружаем справочники Keitaro...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="modal-overlay" onMouseDown={onClose}>
      <div
        className="campaign-modal"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="modal-header">
          <div>
            <h2>Создание кампании</h2>
            <p>Настройте параметры и выберите офферы</p>
          </div>
          <button type="button" className="modal-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <label className="form-field">
              <span>Название кампании</span>
              <input
                value={form.name}
                onChange={(e) => updateField('name', e.target.value)}
                placeholder="test_novikov_de_02"
                required
              />
            </label>

            <div className="form-grid">
              <label className="form-field">
                <span>GEO</span>
<select
  value={form.geo}
  onChange={(e) => updateField('geo', e.target.value)}
>
  {[...new Set(
    references.offers
      .filter((offer) => offer.state === 'active')
      .flatMap((offer) => offer.country || [])
  )]
    .sort()
    .map((geo) => (
      <option key={geo} value={geo}>
        {geo}
      </option>
    ))}
</select>
              </label>

              <label className="form-field">
                <span>Домен</span>
                <select
                  value={form.domain_id}
                  onChange={(e) => updateField('domain_id', e.target.value)}
                  required
                >
                  {references.domains.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="form-field">
                <span>Группа</span>
                <select
                  value={form.group_id}
                  onChange={(e) => updateField('group_id', e.target.value)}
                  required
                >
                  {references.groups.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="form-field">
                <span>Источник трафика</span>
                <select
                  value={form.traffic_source_id}
                  onChange={(e) => updateField('traffic_source_id', e.target.value)}
                  required
                >
                  {references.sources.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="offers-heading">
              <div>
                <h3>Выбор офферов</h3>
                <p>Доступно: {availableOffers.length}</p>
              </div>
              <span className="selected-count">
                Выбрано: {form.offerIds.length}
              </span>
            </div>

            <div className="offer-search">
              <Search size={16} />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Поиск по названию..."
              />
            </div>

            <div className="offer-list">
              {availableOffers.map((offer) => {
                const selected = form.offerIds.includes(offer.id)

                return (
                  <button
                    type="button"
                    key={offer.id}
                    className={`offer-option ${selected ? 'selected' : ''}`}
                    onClick={() => toggleOffer(offer.id)}
                  >
                    <span className="offer-checkbox">
                      {selected && <Check size={14} />}
                    </span>
                    <span className="offer-details">
                      <strong>{offer.name}</strong>
                      <small>
                        ID: {offer.id} · {offer.country.join(', ')}
                      </small>
                    </span>
                    <span className="offer-payout">
                      {offer.payout_value} {offer.payout_currency}
                    </span>
                  </button>
                )
              })}

              {availableOffers.length === 0 && (
                <div className="offer-empty">
                  Подходящие активные офферы не найдены
                </div>
              )}
            </div>

            {error && <div className="modal-error">{error}</div>}
          </div>

          <div className="modal-footer">
            <button
              type="button"
              className="secondary-button"
              onClick={onClose}
            >
              Отмена
            </button>
            <button
              type="submit"
              className="primary-button"
              disabled={saving || !form.offerIds.length}
            >
              {saving ? 'Создание...' : 'Создать кампанию'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default CampaignModal
