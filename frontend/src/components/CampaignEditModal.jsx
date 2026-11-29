
import { useEffect, useMemo, useState } from 'react'
import { X, Plus, Trash2, LoaderCircle } from 'lucide-react'
import { offersApi, referencesApi } from '../api'

function CampaignEditModal({ campaign, onClose, onUpdated }) {
  const [offers, setOffers] = useState([])
  const [catalog, setCatalog] = useState([])
  const [selectedOffer, setSelectedOffer] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function loadData() {
    try {
      setLoading(true)
      setError('')

      const [offersResponse, catalogResponse] = await Promise.all([
        offersApi.getAll(campaign.id),
        referencesApi.getOffers(),
      ])

      setOffers(offersResponse.data)
      setCatalog(catalogResponse.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Не удалось загрузить офферы'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [campaign.id])

  const availableOffers = useMemo(() => {
    const existingIds = offers.map(
      (offer) => offer.keitaro_offer_id
    )

    return catalog.filter((offer) =>
      offer.state === 'active' &&
      (offer.country || []).includes(campaign.geo) &&
      !existingIds.includes(offer.id)
    )
  }, [catalog, offers, campaign.geo])

  async function handleAdd() {
    if (!selectedOffer) return

    const source = catalog.find(
      (offer) => offer.id === Number(selectedOffer)
    )

    if (!source) return

    try {
      setSaving(true)
      setError('')

      await offersApi.create(campaign.id, {
        name: source.name,
        url: null,
        keitaro_offer_id: source.id,
        geo: campaign.geo,
      })

      setSelectedOffer('')
      await loadData()
      onUpdated()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Не удалось добавить оффер'
      )
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(offer) {
    if (offers.length <= 1) {
      setError('В кампании должен остаться хотя бы один оффер')
      return
    }

    if (!window.confirm(`Удалить оффер «${offer.name}»?`)) {
      return
    }

    try {
      setSaving(true)
      setError('')

      await offersApi.delete(offer.id)

      await loadData()
      onUpdated()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Не удалось удалить оффер'
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay" onMouseDown={onClose}>
      <div
        className="campaign-modal"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="modal-header">
          <div>
            <h2>Редактирование кампании</h2>
            <p>{campaign.name} · GEO: {campaign.geo}</p>
          </div>

          <button
            type="button"
            className="modal-close"
            onClick={onClose}
          >
            <X size={20} />
          </button>
        </div>

        <div className="modal-body">
          {loading ? (
            <div className="edit-loading">
              <LoaderCircle className="spin" size={25} />
              <p>Загружаем офферы...</p>
            </div>
          ) : (
            <>
              <div className="offers-heading">
                <div>
                  <h3>Офферы кампании</h3>
                  <p>Всего: {offers.length}</p>
                </div>
              </div>

              <div className="offer-list">
                {offers.map((offer) => (
                  <div className="offer-option" key={offer.id}>
                    <span className="offer-details">
                      <strong>{offer.name}</strong>
                      <small>
                        ID: {offer.keitaro_offer_id ?? 'Локальный'}
                        {' · '}
                        {offer.is_active ? 'Активен' : 'Отключён'}
                      </small>
                    </span>

                    <button
                      type="button"
                      className="delete-offer-button"
                      onClick={() => handleDelete(offer)}
                      disabled={saving || offers.length <= 1}
                      title="Удалить оффер"
                    >
                      <Trash2 size={17} />
                    </button>
                  </div>
                ))}

                {offers.length === 0 && (
                  <div className="offer-empty">
                    Офферы не найдены
                  </div>
                )}
              </div>

              <div className="offers-heading edit-add-heading">
                <div>
                  <h3>Добавить оффер</h3>
                  <p>Доступны активные офферы для {campaign.geo}</p>
                </div>
              </div>

              <div className="edit-add-row">
                <select
                  value={selectedOffer}
                  onChange={(event) =>
                    setSelectedOffer(event.target.value)
                  }
                >
                  <option value="">Выберите оффер</option>

                  {availableOffers.map((offer) => (
                    <option key={offer.id} value={offer.id}>
                      {offer.name}
                    </option>
                  ))}
                </select>

                <button
                  type="button"
                  className="primary-button"
                  onClick={handleAdd}
                  disabled={!selectedOffer || saving}
                >
                  <Plus size={16} />
                  Добавить
                </button>
              </div>

              {availableOffers.length === 0 && (
                <p className="edit-hint">
                  Нет доступных новых офферов для этого GEO.
                </p>
              )}
            </>
          )}

          {error && <div className="modal-error">{error}</div>}
        </div>

        <div className="modal-footer">
          <button
            type="button"
            className="secondary-button"
            onClick={onClose}
          >
            Закрыть
          </button>
        </div>
      </div>
    </div>
  )
}

export default CampaignEditModal
