
import { useEffect, useState } from 'react'
import {
  LayoutDashboard,
  Megaphone,
  Layers3,
  Settings,
  Bell,
  Search,
  Plus,
  ChevronDown,
  Activity,
  Target,
  MoreHorizontal,
  ArrowUpRight,
  Radio,
  CircleHelp,
} from 'lucide-react'

import './App.css'
import { campaignsApi, offersApi } from './api'
import CampaignModal from './components/CampaignModal'
import CampaignEditModal from './components/CampaignEditModal'

function App() {
  const [showCampaignModal, setShowCampaignModal] = useState(false)
  const [activePage, setActivePage] = useState('Обзор')
  const [search, setSearch] = useState('')
  const [campaigns, setCampaigns] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activeMenu, setActiveMenu] = useState(null)
  const [selectedCampaign, setSelectedCampaign] = useState(null)
  

  useEffect(() => {
    async function loadCampaigns() {
      try {
        setLoading(true)
        setError('')

        const response = await campaignsApi.getAll()

        const campaignsWithOffers = await Promise.all(
          response.data.map(async (campaign) => {
            try {
              const offersResponse = await offersApi.getAll(campaign.id)

              return {
                ...campaign,
                offers: offersResponse.data.length,
              }
            } catch {
              return { ...campaign, offers: 0 }
            }
          })
        )

        setCampaigns(campaignsWithOffers)
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          'Не удалось загрузить кампании'
        )
      } finally {
        setLoading(false)
      }
    }

    loadCampaigns()
  }, [])

  const menu = [
    {
      title: 'Рабочее пространство',
      items: [
        { name: 'Обзор', icon: LayoutDashboard },
        { name: 'Кампании', icon: Megaphone },
        { name: 'Офферы', icon: Layers3 },
      ],
    },
    {
      title: 'Система',
      items: [
        { name: 'Настройки', icon: Settings },
      ],
    },
  ]

  const filteredCampaigns = campaigns.filter((campaign) =>
    campaign.name.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Activity size={23} strokeWidth={2.5} />
          </div>

          <div className="brand-name">
            <span>adrobot</span>
            <small>CAMPAIGN PLATFORM</small>
          </div>
        </div>

        <div className="workspace">
          <div className="workspace-avatar">A</div>

          <div className="workspace-info">
            <strong>Adrobot Workspace</strong>
            <span>Рабочее пространство</span>
          </div>

          <ChevronDown size={16} />
        </div>

        <nav className="navigation">
          {menu.map((section) => (
            <div className="nav-section" key={section.title}>
              <div className="nav-label">{section.title}</div>

              {section.items.map((item) => {
                const Icon = item.icon

                return (
                  <button
                    key={item.name}
                    className={`nav-item ${
                      activePage === item.name ? 'active' : ''
                    }`}
                    onClick={() => setActivePage(item.name)}
                  >
                    <Icon size={18} />
                    <span>{item.name}</span>
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-icon">
              <CircleHelp size={18} />
            </div>

            <strong>Нужна помощь?</strong>
            <p>Документация и поддержка Adrobot</p>

            <button
              onClick={() =>
                alert('Раздел документации будет добавлен позже')
              }
            >
              Открыть справку <ArrowUpRight size={14} />
            </button>
          </div>

          <div className="user-profile">
            <div className="user-avatar">N</div>

            <div className="user-info">
              <strong>Администратор</strong>
              <span>Локальный аккаунт</span>
            </div>

            <MoreHorizontal size={19} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>Adrobot</span>
            <span className="breadcrumb-divider">/</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-actions">
            <div className="connection-status">
              <span className="status-dot" />
              Keitaro API
              <span className="connection-label">Подключено</span>
            </div>

            <button className="icon-button" aria-label="Уведомления">
              <Bell size={19} />
              <span className="notification-dot" />
            </button>

            <div className="topbar-avatar">N</div>
          </div>
        </header>

        <div className="page-container">
          <section className="page-heading">
            <div>
              <div className="eyebrow">ПАНЕЛЬ УПРАВЛЕНИЯ</div>

              <h1>
                {activePage === 'Обзор' ? 'Обзор' : activePage}
              </h1>

              <p>
                Управляйте рекламными кампаниями и офферами в одном месте.
              </p>
            </div>

            <button
              className="primary-button"
              onClick={() => setShowCampaignModal(true)}
            >
              <Plus size={18} />
              Создать кампанию
            </button>
          </section>

          {error && (
            <div className="modal-error">
              {error}
            </div>
          )}

          <section className="stats-grid">
            <StatCard
              title="Всего кампаний"
              value={String(campaigns.length).padStart(2, '0')}
              change="В локальной базе"
              icon={Megaphone}
              color="purple"
            />

            <StatCard
              title="Кампании в Keitaro"
              value={String(
                campaigns.filter(
                  (campaign) => campaign.keitaro_campaign_id
                ).length
              ).padStart(2, '0')}
              change="Связаны с Keitaro"
              icon={Activity}
              color="green"
            />

            <StatCard
              title="Всего офферов"
              value={String(
                campaigns.reduce(
                  (total, campaign) => total + (campaign.offers || 0),
                  0
                )
              ).padStart(2, '0')}
              change="В кампаниях"
              icon={Layers3}
              color="blue"
            />

            <StatCard
              title="Средний CR"
              value="—"
              change="Нет данных статистики"
              icon={Target}
              color="orange"
            />
          </section>

          <section className="content-card">
            <div className="card-heading">
              <div>
                <h2>Последние кампании</h2>
                <p>Список рекламных кампаний</p>
              </div>

              <button
                className="secondary-button"
                onClick={() => setActivePage('Кампании')}
              >
                Все кампании <ArrowUpRight size={15} />
              </button>
            </div>

            <div className="table-toolbar">
              <div className="search-box">
                <Search size={17} />

                <input
                  placeholder="Поиск кампании..."
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                />
              </div>

              <button className="filter-button">
                Все статусы <ChevronDown size={15} />
              </button>
            </div>

            <div className="table-wrapper">
              <table className="campaign-table">
                <thead>
                  <tr>
                    <th>Название кампании</th>
                    <th>GEO</th>
                    <th>Домен</th>
                    <th>Офферы</th>
                    <th>Статус</th>
                    <th>Дата создания</th>
                    <th></th>
                  </tr>
                </thead>

                <tbody>
                  {loading ? (
                    <tr>
                      <td colSpan="7" className="empty-state">
                        Загрузка кампаний...
                      </td>
                    </tr>
                  ) : (
                    <>
                      {filteredCampaigns.map((campaign) => (
                        <tr key={campaign.id}>
                          <td>
                            <div className="campaign-name">
                              <div className="campaign-icon">
                                <Radio size={17} />
                              </div>

                              <strong>{campaign.name}</strong>
                            </div>
                          </td>

                          <td>
                            <span className="geo-badge">
                              {campaign.geo}
                            </span>
                          </td>

                          <td className="domain-cell">
                            {campaign.domain}
                          </td>

                          <td>{campaign.offers}</td>

                          <td>
                            <span
                              className={`status-badge ${
                                campaign.keitaro_campaign_id
                                  ? 'success'
                                  : 'paused'
                              }`}
                            >
                              <span />
                              {campaign.keitaro_campaign_id
                                ? 'В Keitaro'
                                : 'Локальная'}
                            </span>
                          </td>

                          <td className="date-cell">
                            {campaign.created_at
                              ? new Date(
                                  campaign.created_at
                                ).toLocaleDateString('ru-RU')
                              : '—'}
                          </td>

                          <td>
<div className="row-actions">
  <button
    className="row-action"
    aria-label="Действия"
    onClick={() =>
      setActiveMenu(
        activeMenu === campaign.id ? null : campaign.id
      )
    }
  >
    <MoreHorizontal size={19} />
  </button>

  {activeMenu === campaign.id && (
    <div className="action-menu">
      <button
        onClick={() => {
          setSelectedCampaign(campaign)
          setActiveMenu(null)
        }}
      >
        Редактировать кампанию
      </button>

      <button
        onClick={() => {
          window.location.reload()
        }}
      >
        Обновить список
      </button>
    </div>
  )}
</div>
                          </td>
                        </tr>
                      ))}

                      {filteredCampaigns.length === 0 && (
                        <tr>
                          <td colSpan="7" className="empty-state">
                            Кампании не найдены
                          </td>
                        </tr>
                      )}
                    </>
                  )}
                </tbody>
              </table>
            </div>

            <div className="table-footer">
              <span>
                Показано {filteredCampaigns.length} из {campaigns.length} кампаний
              </span>

              <span>Данные из Backend API</span>
            </div>
          </section>

          <footer className="page-footer">
            <span>© 2026 Adrobot</span>
            <span>Campaign Management Platform</span>
          </footer>
        </div>
      </main>

      {showCampaignModal && (
        <CampaignModal
          onClose={() => setShowCampaignModal(false)}
          onCreated={() => window.location.reload()}
        />
      )}

      {selectedCampaign && (
        <CampaignEditModal
          campaign={selectedCampaign}
          onClose={() => setSelectedCampaign(null)}
          onUpdated={() => window.location.reload()}
        />
      )}
    </div>
  )
}

function StatCard({ title, value, change, icon: Icon, color }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{title}</span>

        <div className={`stat-icon ${color}`}>
          <Icon size={19} />
        </div>
      </div>

      <div className="stat-value">{value}</div>
      <div className="stat-change">{change}</div>
    </div>
  )
}

export default App
