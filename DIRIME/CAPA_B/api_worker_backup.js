addEventListener('fetch', event => {
  event.respondWith(handleRequest(event.request))
})

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
}

async function handleRequest(request) {
  if (request.method === 'OPTIONS') {
    return new Response(null, { headers: corsHeaders })
  }

  const url = new URL(request.url)
  const path = url.pathname
  const method = request.method

  try {
    if (path === '/api/health') {
      return jsonResponse({ status: 'ok', version: '0.5.0', scalar: 0.88, timestamp: new Date().toISOString() })
    }

    if (path === '/api/notaria/status') {
      return jsonResponse({ scalar_s: 0.88, cristales: 42, term: 'activo', seal: 'activo', timestamp: new Date().toISOString() })
    }

    if (path === '/api/alias') {
      return jsonResponse({ aliases: [{ key: 'elpulsar', value: 'elpulsar.app' }, { key: 'api', value: '/api' }, { key: 'health', value: '/api/health' }, { key: 'notaria', value: '/api/notaria/status' }, { key: 'agents', value: '/api/agents/status' }, { key: 'lastdinner', value: '/api/lastdinner/status' }, { key: 'mcp', value: '/api/mcp/registry' }] })
    }

    if (path === '/api/sprint') {
      return jsonResponse({ current: 'S7', status: 'ACTIVE', phase: 'AGENTS_SATELLITALS', target_scalar: 0.92 })
    }

    if (path === '/api/agents/status') {
      return jsonResponse({ agents: [{ id: 'SES_PATH_001_S7_corpus_indexer', alias: 'corpus_indexer', type: 'corpus_indexer', phase: 'IDLE', seal: 'a1b2c3d4', path_id: 'PATH_001', sprint_id: 'S7' }, { id: 'SES_PATH_002_S7_scheduler', alias: 'scheduler_master', type: 'scheduler', phase: 'ACTIVE', seal: 'e5f6g7h8', path_id: 'PATH_002', sprint_id: 'S7' }] })
    }

    if (path === '/api/lastdinner/status') {
      return jsonResponse({ session_id: 'LD_S7_FINAL', phase: 'CLOSED', prerequisites_met: true, agents_count: 2, seal_hash: null })
    }

    if (path === '/api/lastdinner/agents') {
      return jsonResponse({ agents: [{ alias: 'corpus_indexer', status: 'IDLE', seal_active: true }, { alias: 'scheduler_master', status: 'ACTIVE', seal_active: true }] })
    }

    if (path === '/api/mcp/registry') {
      return jsonResponse({ servers: [{ name: 'elpulsar-mcp', version: '0.1.0', endpoint: 'stdio', tools: ['elpulsar_health', 'elpulsar_scalar', 'elpulsar_list_resources'], active: true }, { name: 'dirime-mcp', version: '0.1.0', endpoint: 'stdio', tools: ['dirime_get_state', 'dirime_run_agent'], active: true }] })
    }

    if (path === '/api/greenknowledge') {
      return jsonResponse({ terms: [{ key: 'sustainability', en: 'Sustainability', zh: '可持续性', es: 'Sostenibilidad' }, { key: 'scalar', en: 'Scalar S', zh: '标量S', es: 'Scalar S' }, { key: 'seal', en: 'Seal of Secrecy', zh: '保密印章', es: 'Sello de Secrecy' }], count: 3 })
    }

    if (path === '/api/notaria/act' && method === 'POST') {
      const body = await request.json()
      return jsonResponse({ success: true, act_id: 'ACT_' + Date.now(), alias_act: body.alias_act || 'UNKNOWN', type: body.type || 'GENERIC', timestamp: new Date().toISOString(), seal: 'SEAL_' + Math.random().toString(36).substring(2, 10) })
    }

    return new Response('Not Found', { status: 404, headers: corsHeaders })
  } catch (e) {
    return jsonResponse({ error: e.message }, 500)
  }
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data, null, 2), { status, headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' } })
}
