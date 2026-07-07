let filtroBlocoAtual = 'todos';
let filtroDepartamentoAtual = 'todos';
let filtroCategoriaAtual = 'todas';
let dadosGlobaisTabela = [];

document.addEventListener('DOMContentLoaded', () => {
    fetchDadosAPI();
});

const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
    ? 'http://127.0.0.1:5000' 
    : 'https://NOME-DO-SEU-APP-SERVICE.azurewebsites.net'; // TODO: Substituir pela URL real do Azure

async function fetchDadosAPI() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/dados`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        
        dadosGlobaisTabela = data.tabela; // Armazena os dados brutos
        
        popularSelectBlocos(data.blocos);
        popularSelectDepartamentos(data.departamentos);
        updateDashboardTotals();
        renderizarGrafico(data.kpis);
        renderizarTabela(data.tabela);
        configurarFiltroCards();
        
    } catch (error) {
        console.error("Erro ao buscar dados da API:", error);
        // Exibir erro na tela para o usuário (fallback)
        document.getElementById('kpi-container').innerHTML = `<p style="color: red; grid-column: 1 / -1;">Erro ao carregar dados: ${error.message}</p>`;
    }
}

function atualizarKPIs(kpis) {
    document.getElementById('kpi-depreciada').innerText = kpis['Já Depreciada'] || 0;
    document.getElementById('kpi-este-ano').innerText = kpis['Deprecia este Ano'] || 0;
    document.getElementById('kpi-fora').innerText = kpis['Fora de depreciação'] || 0;
    document.getElementById('kpi-garantia').innerText = kpis['Na Garantia'] || 0;
    document.getElementById('kpi-sem-data').innerText = kpis['Sem Data Registrada'] || 0;
}

function atualizarPrioridades(prioridades) {
    if(!prioridades) return;
    document.getElementById('pri-0').innerText = prioridades['0'] || 0;
    document.getElementById('pri-1').innerText = prioridades['1'] || 0;
    document.getElementById('pri-2').innerText = prioridades['2'] || 0;
}

function renderizarGrafico(kpis) {
    const ctx = document.getElementById('distribuicaoChart').getContext('2d');
    
    // Obter cores do CSS (CSS Variables) para manter o tema sincronizado
    const style = getComputedStyle(document.body);
    const colors = {
        'Já Depreciada': style.getPropertyValue('--color-depreciada').trim(),
        'Deprecia este Ano': style.getPropertyValue('--color-este-ano').trim(),
        'Fora de depreciação': style.getPropertyValue('--color-fora').trim(),
        'Na Garantia': style.getPropertyValue('--color-garantia').trim(),
        'Sem Data Registrada': style.getPropertyValue('--color-sem-data').trim()
    };

    const labels = Object.keys(kpis);
    const data = Object.values(kpis);
    const backgroundColor = labels.map(label => colors[label] || '#999');

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: backgroundColor,
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: style.getPropertyValue('--text-primary').trim(),
                        padding: 20,
                        font: { family: 'Inter', size: 12 }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleFont: { family: 'Inter', size: 13 },
                    bodyFont: { family: 'Inter', size: 14 },
                    padding: 12,
                    cornerRadius: 8,
                    displayColors: true
                }
            },
            cutout: '65%'
        }
    });
}

function renderizarTabela(ativos) {
    const tbody = document.getElementById('tabela-body');
    tbody.innerHTML = ''; // Limpar tabela atual
    
    if (ativos.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align: center;">Nenhum ativo encontrado</td></tr>';
        return;
    }

    ativos.forEach(ativo => {
        const tr = document.createElement('tr');
        
        // Mapear classes CSS para os badges baseado no status
        const classMap = {
            'Já Depreciada': 'depreciada',
            'Deprecia este Ano': 'este-ano',
            'Fora de depreciação': 'fora',
            'Na Garantia': 'garantia',
            'Sem Data Registrada': 'sem-data'
        };
        
        const badgeClass = classMap[ativo.Classificacao_Dash] || '';

        const priLabels = {
            0: { texto: '0 - Crítica', classe: 'pri-0' },
            1: { texto: '1 - Média', classe: 'pri-1' },
            2: { texto: '2 - Baixa', classe: 'pri-2' }
        };
        const p = priLabels[ativo.Prioridade] || priLabels[2];

        tr.setAttribute('data-bloco', ativo.Bloco);
        tr.setAttribute('data-departamento', ativo.Departamento);
        tr.setAttribute('data-categoria', ativo.Classificacao_Dash);
        tr.innerHTML = `
            <td><strong>${ativo.Tag}</strong></td>
            <td>${ativo.Tipo}</td>
            <td>${ativo.Departamento}</td>
            <td>${ativo.Status}</td>
            <td><span class="badge ${p.classe}">${p.texto}</span></td>
            <td><span class="badge ${badgeClass}">${ativo.Classificacao_Dash}</span></td>
        `;
        tbody.appendChild(tr);
    });
}

function popularSelectBlocos(blocos) {
    const select = document.getElementById('bloco-select');
    if (!select) return;

    // Adiciona as opções dinamicamente
    blocos.forEach(bloco => {
        const option = document.createElement('option');
        option.value = bloco;
        option.textContent = bloco;
        select.appendChild(option);
    });

    // Adiciona o ouvinte de eventos para filtrar as linhas
    select.addEventListener('change', (e) => {
        filtroBlocoAtual = e.target.value;
        aplicarFiltrosTabela();
    });
}

function popularSelectDepartamentos(departamentos) {
    const select = document.getElementById('depto-select');
    if (!select || !departamentos) return;

    // Adiciona as opções dinamicamente
    departamentos.forEach(depto => {
        const option = document.createElement('option');
        option.value = depto;
        option.textContent = depto;
        select.appendChild(option);
    });

    select.addEventListener('change', (e) => {
        filtroDepartamentoAtual = e.target.value;
        aplicarFiltrosTabela();
    });
}

function configurarFiltroCards() {
    const cards = document.querySelectorAll('.card');
    
    cards.forEach(card => {
        card.addEventListener('click', () => {
            const categoriaCard = card.getAttribute('data-categoria');
            
            // Se clicar no card que já está ativo, desativa o filtro (mostra todas)
            if (card.classList.contains('active')) {
                card.classList.remove('active');
                filtroCategoriaAtual = 'todas';
            } else {
                // Remove a classe 'active' de todos os cards
                cards.forEach(c => c.classList.remove('active'));
                // Adiciona a classe 'active' ao card clicado
                card.classList.add('active');
                filtroCategoriaAtual = categoriaCard;
            }
            
            aplicarFiltrosTabela();
        });
    });
}

function aplicarFiltrosTabela() {
    const linhas = document.querySelectorAll('#tabela-body tr');

    linhas.forEach(linha => {
        const linhaBloco = linha.getAttribute('data-bloco');
        const linhaDepto = linha.getAttribute('data-departamento');
        const linhaCategoria = linha.getAttribute('data-categoria');
        
        const matchBloco = (filtroBlocoAtual === 'todos' || linhaBloco === filtroBlocoAtual);
        const matchDepto = (filtroDepartamentoAtual === 'todos' || linhaDepto === filtroDepartamentoAtual);
        const matchCategoria = (filtroCategoriaAtual === 'todas' || linhaCategoria === filtroCategoriaAtual);
        
        if (matchBloco && matchDepto && matchCategoria) {
            linha.style.display = ''; // Mostra a linha
        } else {
            linha.style.display = 'none'; // Oculta a linha
        }
    });

    updateDashboardTotals();
}

function updateDashboardTotals() {
    const contagemPrioridades = { '0': 0, '1': 0, '2': 0 };
    const contagemKPIs = {
        'Já Depreciada': 0,
        'Deprecia este Ano': 0,
        'Fora de depreciação': 0,
        'Na Garantia': 0,
        'Sem Data Registrada': 0
    };

    dadosGlobaisTabela.forEach(ativo => {
        const matchBloco = (filtroBlocoAtual === 'todos' || ativo.Bloco === filtroBlocoAtual);
        const matchDepto = (filtroDepartamentoAtual === 'todos' || ativo.Departamento === filtroDepartamentoAtual);
        const matchCategoria = (filtroCategoriaAtual === 'todas' || ativo.Classificacao_Dash === filtroCategoriaAtual);
        
        // Verifica se a linha passa pelos filtros de dropdown (Bloco e Depto)
        // OBS: Para contar os KPIs, ignoramos o filtroCategoriaAtual (se não, o KPI clicado ficaria sozinho)
        if (matchBloco && matchDepto) {
            // Conta os KPIs gerais
            const cat = ativo.Classificacao_Dash;
            if (contagemKPIs[cat] !== undefined) {
                contagemKPIs[cat]++;
            }
            
            // Conta as prioridades APENAS se passar também no filtro da categoria (Cross-filtering completo)
            if (matchCategoria) {
                const pri = String(ativo.Prioridade);
                if (contagemPrioridades[pri] !== undefined) {
                    contagemPrioridades[pri]++;
                } else {
                    contagemPrioridades['2']++;
                }
            }
        }
    });

    atualizarKPIs(contagemKPIs);
    atualizarPrioridades(contagemPrioridades);
}
