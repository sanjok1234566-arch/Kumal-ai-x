package com.kumalai.x

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import java.util.Locale
import kotlin.math.max
import kotlin.random.Random

private data class Coin(val symbol: String, val price: Double, val change: Double)
private data class Vote(val agent: String, val signal: String, val reason: String)
private data class Trade(val symbol: String, val side: String, val amount: Double, val note: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); setContent { KumalApp() } }
}

@Composable
private fun KumalApp() {
    var cash by remember { mutableDoubleStateOf(500.0) }
    var equity by remember { mutableDoubleStateOf(500.0) }
    var running by remember { mutableStateOf(false) }
    var ticks by remember { mutableIntStateOf(0) }
    var coins by remember { mutableStateOf(listOf(Coin("BTC", 92000.0, 0.0), Coin("ETH", 3200.0, 0.0), Coin("SOL", 180.0, 0.0), Coin("BNB", 690.0, 0.0), Coin("XRP", 2.2, 0.0))) }
    var votes by remember { mutableStateOf(listOf<Vote>()) }
    var trades by remember { mutableStateOf(listOf<Trade>()) }
    var risk by remember { mutableFloatStateOf(1f) }
    var status by remember { mutableStateOf("PAPER MODE · NO EXCHANGE CONNECTION") }
    fun tick() {
        coins = coins.map { c -> val pct = Random.nextDouble(-0.018, 0.018); c.copy(price = c.price * (1 + pct), change = pct * 100) }
        val selected = coins.first()
        val momentum = selected.change > 0.25
        val meanRev = selected.change < -0.8
        val trend = selected.change > 0.5
        val volatility = kotlin.math.abs(selected.change) > 1.4
        val newVotes = listOf(
            Vote("Trend Agent", if (trend) "BUY" else "HOLD", "Short-window drift ${fmt(selected.change)}%"),
            Vote("Momentum Agent", if (momentum) "BUY" else "HOLD", "Momentum threshold 0.25%"),
            Vote("Mean-Reversion Agent", if (meanRev) "BUY" else "HOLD", "Oversold threshold -0.8%"),
            Vote("Volatility Agent", if (volatility) "REDUCE" else "ALLOW", "Absolute move ${fmt(kotlin.math.abs(selected.change))}%"),
            Vote("Risk Governor", if (volatility) "BLOCK" else "ALLOW", "Max simulated allocation 5% of equity")
        )
        votes = newVotes
        val approvals = newVotes.count { it.signal == "BUY" }
        if (running && approvals >= 2 && !volatility && cash > 10) {
            val spend = minOf(cash, equity * 0.05 * risk)
            if (spend >= 5) { cash -= spend; trades = listOf(Trade("BTC", "PAPER BUY", spend, "${approvals}/3 strategy votes; risk governor approved")) + trades; status = "Paper order simulated · no real funds used" }
        }
        ticks++
        equity = cash + (500.0 - cash) * (1 + Random.nextDouble(-0.01, 0.01))
    }
    MaterialTheme(colorScheme = darkColorScheme()) {
        Scaffold { pad -> LazyColumn(Modifier.fillMaxSize().padding(pad).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            item { Text("KUMAL AI X", style = MaterialTheme.typography.headlineLarge); Text("MULTI-AGENT PAPER TRADING LAB", style = MaterialTheme.typography.labelMedium) }
            item { Card { Column(Modifier.padding(16.dp)) { Text("Virtual portfolio", style = MaterialTheme.typography.titleMedium); Text("€${fmt(equity)}", style = MaterialTheme.typography.headlineLarge); Text("Cash €${fmt(cash)}  ·  Starting capital €500  ·  Tick $ticks"); Text("$status") } } }
            item { Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { Button(onClick = { running = !running; status = if (running) "AUTONOMOUS PAPER MODE RUNNING" else "PAUSED" }) { Text(if (running) "Pause" else "Start paper mode") }; OutlinedButton(onClick = { tick() }) { Text("Run one cycle") }; OutlinedButton(onClick = { running = false; cash = 500.0; equity = 500.0; trades = emptyList(); ticks = 0; status = "RESET · PAPER ONLY" }) { Text("Reset") } } }
            item { Text("Risk governor · position size", style = MaterialTheme.typography.titleMedium); Text("${(risk * 5).toInt()}% maximum simulated allocation"); Slider(value = risk, onValueChange = { risk = it }, valueRange = 0.2f..1f) }
            item { Text("Market watch · synthetic prices", style = MaterialTheme.typography.titleMedium) }
            items(coins) { c -> Card { Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween) { Text(c.symbol); Text("$${fmt(c.price)}"); Text("${fmt(c.change)}%") } } }
            item { Text("Agent council", style = MaterialTheme.typography.titleMedium) }
            items(votes) { v -> Card { Column(Modifier.padding(12.dp)) { Text("${v.agent}  ·  ${v.signal}", style = MaterialTheme.typography.titleSmall); Text(v.reason, style = MaterialTheme.typography.bodySmall) } } }
            item { Text("Paper trade journal", style = MaterialTheme.typography.titleMedium) }
            if (trades.isEmpty()) item { Text("No simulated trades yet. Start paper mode or run a cycle.") }
            items(trades.take(30)) { t -> Card { Column(Modifier.padding(12.dp)) { Text("${t.side} ${t.symbol} · €${fmt(t.amount)}"); Text(t.note, style = MaterialTheme.typography.bodySmall) } } }
            item { Text("Safety: simulated prices and fills only. No live trading, exchange connection, trained AI, or profit guarantee.", style = MaterialTheme.typography.bodySmall) }
        } }
    }
}

private fun fmt(v: Double) = String.format(Locale.US, "%.2f", v)
