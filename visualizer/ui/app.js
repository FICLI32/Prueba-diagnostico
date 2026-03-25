const width = 800;
const height = 500;
const margin = { top: 20, right: 30, bottom: 30, left: 120 };
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;

const svg = d3.select("#chart-container")
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

// Escalas
const xScale = d3.scaleLinear().range([0, innerWidth]);
const yScale = d3.scaleBand().range([0, innerHeight]).padding(0.1);

// Ejes
const yAxisGroup = svg.append("g");
const xAxisGroup = svg.append("g").attr("transform", `translate(0,${innerHeight})`);

// Función principal de actualización
async function updateChart() {
    try {
        const response = await fetch('/api/data');
        const dataObj = await response.json();

        let dataArray = Object.entries(dataObj).map(([word, count]) => ({ word, count }));
        
        dataArray.sort((a, b) => b.count - a.count);
        
        const topN = parseInt(document.getElementById('topN').value) || 15;
        
        dataArray = dataArray.slice(0, topN);

        xScale.domain([0, d3.max(dataArray, d => d.count) || 1]);
        yScale.domain(dataArray.map(d => d.word));

        yAxisGroup.transition().duration(750).call(d3.axisLeft(yScale));
        xAxisGroup.transition().duration(750).call(d3.axisBottom(xScale).ticks(5));

        const bars = svg.selectAll(".bar")
            .data(dataArray, d => d.word);

        bars.enter()
            .append("rect")
            .attr("class", "bar")
            .attr("y", d => yScale(d.word))
            .attr("height", yScale.bandwidth())
            .attr("x", 0)
            .attr("width", 0) 
            .merge(bars) 
            .transition().duration(750)
            .attr("y", d => yScale(d.word))
            .attr("height", yScale.bandwidth())
            .attr("width", d => xScale(d.count));

        bars.exit()
            .transition().duration(750)
            .attr("width", 0)
            .remove();

    } catch (error) {
        console.error("Error obteniendo datos:", error);
    }
}

document.getElementById('topN').addEventListener('change', updateChart);

// Polling: Actualizar el gráfico cada 3 segundos para el "tiempo real"
setInterval(updateChart, 3000);

updateChart();