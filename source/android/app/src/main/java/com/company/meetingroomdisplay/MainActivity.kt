package com.company.meetingroomdisplay

import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.compose.foundation.background
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import java.time.Duration
import java.time.LocalDateTime
import java.time.OffsetDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlinx.coroutines.delay

private val AppBackground = Color(0xFF0D1117)
private val Panel = Color(0xFF161B22)
private val Available = Color(0xFF27AE60)
private val InUse = Color(0xFFE74C3C)
private val Upcoming = Color(0xFFF2C94C)
private val SetupBackground = Color(0xFFF4F6FA)
private val SetupCard = Color(0xFFFFFFFF)
private val SetupText = Color(0xFF172033)
private val SetupSecondary = Color(0xFF657086)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        enableEdgeToEdge()
        enterImmersiveMode()
        setContent {
            MaterialTheme { MeetingRoomApp() }
        }
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) enterImmersiveMode()
    }

    private fun enterImmersiveMode() {
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowInsetsControllerCompat(window, window.decorView).apply {
            hide(WindowInsetsCompat.Type.systemBars())
            systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
    }
}

@Composable
fun MeetingRoomApp(displayViewModel: DisplayViewModel = viewModel()) {
    val state by displayViewModel.state.collectAsStateWithLifecycle()
    Surface(color = if (state.setupMode) SetupBackground else AppBackground, modifier = Modifier.fillMaxSize()) {
        when {
            state.setupMode -> SetupScreen(
                state = state,
                canExit = state.schedule != null,
                onLoadRooms = displayViewModel::loadRooms,
                onBindRoom = displayViewModel::bindRoom,
                onExit = displayViewModel::exitAdmin,
            )
            state.loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Color.White)
            }
            state.schedule == null -> ErrorScreen(
                message = state.error ?: "暂无数据",
                onReconfigure = displayViewModel::enterAdmin,
            )
            else -> ScheduleScreen(state.schedule!!, state.offline, state.backgroundBitmap, displayViewModel::enterAdmin)
        }
    }
}

@Composable
private fun SetupScreen(
    state: DisplayUiState,
    canExit: Boolean,
    onLoadRooms: (String, String) -> Unit,
    onBindRoom: (String, RoomInfoDto) -> Unit,
    onExit: () -> Unit,
) {
    var pin by remember { mutableStateOf("") }
    var serverUrl by remember(state.serverUrl) { mutableStateOf(state.serverUrl) }
    Column(Modifier.fillMaxSize().padding(32.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Column {
                Text("设备管理", color = SetupText, fontSize = 32.sp, fontWeight = FontWeight.Bold)
                Text("选择这台门牌对应的会议室", color = SetupSecondary, fontSize = 17.sp, modifier = Modifier.padding(top = 6.dp))
            }
            if (canExit) Text("返回门牌", color = Color(0xFF69A7FF), modifier = Modifier.clickable(onClick = onExit).padding(12.dp))
        }
        OutlinedTextField(
            value = serverUrl,
            onValueChange = { serverUrl = it },
            label = { Text("服务端地址") },
            placeholder = { Text("http://192.168.1.10:8080") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth().padding(top = 24.dp),
            colors = setupFieldColors(),
        )
        Row(Modifier.fillMaxWidth().padding(top = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(
                value = pin,
                onValueChange = { pin = it },
                label = { Text("管理员 PIN") },
                singleLine = true,
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Text),
                modifier = Modifier.weight(1f),
                colors = setupFieldColors(),
            )
            Button(onClick = { onLoadRooms(pin, serverUrl) }, enabled = !state.adminLoading, modifier = Modifier.padding(start = 14.dp)) {
                Text(if (state.adminLoading) "加载中" else "读取会议室")
            }
        }
        state.error?.let { Text(it, color = InUse, modifier = Modifier.padding(top = 12.dp)) }
        LazyColumn(Modifier.fillMaxWidth().padding(top = 18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(state.rooms) { room ->
                Row(
                    Modifier.fillMaxWidth().background(SetupCard, RoundedCornerShape(14.dp)).clickable { onBindRoom(pin, room) }.padding(18.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text(room.name, color = SetupText, fontSize = 20.sp, fontWeight = FontWeight.SemiBold)
                    Text(room.capacity?.let { "$it 人" } ?: "容量未知", color = SetupSecondary, fontSize = 17.sp)
                }
            }
        }
    }
}

@Composable
private fun setupFieldColors() = OutlinedTextFieldDefaults.colors(
    focusedTextColor = SetupText,
    unfocusedTextColor = SetupText,
    focusedContainerColor = SetupCard,
    unfocusedContainerColor = SetupCard,
    cursorColor = Color(0xFF356DF3),
    focusedLabelColor = Color(0xFF356DF3),
    unfocusedLabelColor = SetupSecondary,
    focusedBorderColor = Color(0xFF356DF3),
    unfocusedBorderColor = Color(0xFFC8D0DD),
)

@Composable
private fun ErrorScreen(message: String, onReconfigure: () -> Unit) {
    Column(
        modifier = Modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        Text("门牌暂时离线", color = Color.White, fontSize = 30.sp, fontWeight = FontWeight.Bold)
        Text(message, color = Color(0xFF9BA7B4), modifier = Modifier.padding(top = 12.dp))
        Text(
            "如果服务器地址已经变更，请重新配置连接地址",
            color = Color(0xFF9BA7B4),
            modifier = Modifier.padding(top = 8.dp),
        )
        Button(onClick = onReconfigure, modifier = Modifier.padding(top = 24.dp)) {
            Text("重新配置服务器")
        }
    }
}

@Composable
private fun ScheduleScreen(schedule: RoomScheduleDto, offline: Boolean, backgroundBitmap: android.graphics.Bitmap?, onAdmin: () -> Unit) {
    val config = schedule.displayConfig
    val background = parseColor(config.backgroundColor, AppBackground)
    val panel = parseColor(config.panelColor, Panel)
    val text = parseColor(config.textColor, Color.White)
    val secondary = parseColor(config.secondaryTextColor, Color(0xFF9BA7B4))
    val theme = parseColor(config.themeColor, Color(0xFF4C8DFF))
    val statusColor = when (schedule.state) {
        "in_use" -> parseColor(config.inUseStatusColor, InUse)
        "upcoming" -> parseColor(config.upcomingStatusColor, Upcoming)
        else -> parseColor(config.availableStatusColor, Available)
    }
    Box(Modifier.fillMaxSize().background(background)) {
        if (backgroundBitmap != null) {
            Image(backgroundBitmap.asImageBitmap(), null, Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
            Box(Modifier.fillMaxSize().background(background.copy(alpha = config.backgroundOverlay.coerceIn(0f, .9f))))
        }
        Row(Modifier.fillMaxSize().padding(config.contentPadding.coerceIn(12, 64).dp)) {
            val agendaWeight = config.agendaWidthPercent.coerceIn(25, 50) / 100f
            if (config.agendaSide == "left") {
                AgendaPanel(schedule, panel, text, secondary, theme, Modifier.weight(agendaWeight).fillMaxHeight())
                Spacer(Modifier.width(28.dp))
            }
            Column(Modifier.weight(1f - agendaWeight).fillMaxHeight()) {
                ClockHeader(text, secondary, onAdmin)
                val meetingAlignment = if (config.mainVerticalAlignment == "center") Alignment.CenterStart else Alignment.TopStart
                Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = meetingAlignment) {
                    Column(Modifier.padding(top = if (config.mainVerticalAlignment == "center") 0.dp else 20.dp)) {
                        Text(
                            schedule.roomName,
                            color = text,
                            fontSize = 32.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.pointerInput(Unit) { detectTapGestures(onLongPress = { onAdmin() }) },
                        )
                        Text(
                            schedule.roomCapacity?.let { "可容纳 $it 人" } ?: "容量信息暂缺",
                            color = secondary,
                            fontSize = 17.sp,
                            modifier = Modifier.padding(top = 6.dp),
                        )
                        Row(Modifier.padding(top = 20.dp), verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.size(16.dp).background(statusColor, RoundedCornerShape(8.dp)))
                            Text(stateLabel(schedule.state), color = statusColor, fontSize = 30.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(start = 12.dp))
                            if (offline) Text("  ·  离线数据", color = config.upcomingStatusColor.let { parseColor(it, Upcoming) }, fontSize = 16.sp)
                        }
                        if (offline) {
                            Button(onClick = onAdmin, modifier = Modifier.padding(top = 12.dp)) {
                                Text("重新配置服务器")
                            }
                        }
                        val meeting = schedule.current
                        if (meeting != null) {
                            Text(meeting.topic, color = text, fontSize = 30.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(top = 16.dp))
                            Text("${time(meeting.startAt)} – ${time(meeting.endAt)}  ·  ${duration(meeting)}", color = secondary, fontSize = 19.sp, modifier = Modifier.padding(top = 10.dp))
                        } else {
                            Text("暂无进行中的会议", color = secondary, fontSize = 21.sp, modifier = Modifier.padding(top = 14.dp))
                        }
                    }
                }
                NextMeetingCard(schedule.next, panel, text, secondary, false)
            }
            if (config.agendaSide != "left") {
                Spacer(Modifier.width(28.dp))
                AgendaPanel(schedule, panel, text, secondary, theme, Modifier.weight(agendaWeight).fillMaxHeight())
            }
        }
    }
}

@Composable
private fun ClockHeader(text: Color, secondary: Color, onAdmin: () -> Unit) {
    var now by remember { mutableStateOf(LocalDateTime.now()) }
    var hiddenTapCount by remember { mutableStateOf(0) }
    var lastHiddenTapAt by remember { mutableStateOf(0L) }
    LaunchedEffect(Unit) {
        while (true) {
            now = LocalDateTime.now()
            delay(1_000)
        }
    }
    Column(
        Modifier.fillMaxWidth().pointerInput(Unit) {
            detectTapGestures(onTap = {
                val tappedAt = System.currentTimeMillis()
                hiddenTapCount = if (tappedAt - lastHiddenTapAt <= 3_000) hiddenTapCount + 1 else 1
                lastHiddenTapAt = tappedAt
                if (hiddenTapCount >= 7) {
                    hiddenTapCount = 0
                    onAdmin()
                }
            })
        },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(now.format(DateTimeFormatter.ofPattern("HH:mm")), color = text, fontSize = 58.sp, fontWeight = FontWeight.Bold)
        Text(
            now.format(DateTimeFormatter.ofPattern("yyyy年M月d日 EEEE", Locale.SIMPLIFIED_CHINESE)),
            color = secondary,
            fontSize = 18.sp,
            modifier = Modifier.padding(top = 2.dp),
        )
    }
}

@Composable
private fun AgendaPanel(schedule: RoomScheduleDto, panel: Color, text: Color, secondary: Color, accent: Color, modifier: Modifier) {
        Column(modifier.background(panel.copy(alpha = .88f), RoundedCornerShape(22.dp)).padding(24.dp)) {
            Text("今日日程", color = text, fontSize = 24.sp, fontWeight = FontWeight.Bold)
            LazyColumn(Modifier.padding(top = 18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                items(schedule.meetings) { meeting -> MeetingRow(meeting, meeting.id == schedule.current?.id, text, secondary, accent) }
            }
        }
}

@Composable
private fun NextMeetingCard(meeting: MeetingDto?, panel: Color, text: Color, secondary: Color, addTopMargin: Boolean) {
    Column(Modifier.fillMaxWidth().padding(top = if (addTopMargin) 28.dp else 0.dp).background(panel.copy(alpha = .88f), RoundedCornerShape(18.dp)).padding(20.dp)) {
        Text("下一场会议", color = secondary, fontSize = 16.sp)
        if (meeting == null) {
            Text("今日暂无后续会议", color = text, fontSize = 23.sp, modifier = Modifier.padding(top = 10.dp))
        } else {
            Text(meeting.topic, color = text, fontSize = 24.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 10.dp))
            Text("${time(meeting.startAt)} – ${time(meeting.endAt)}  ·  ${duration(meeting)}", color = secondary, fontSize = 17.sp, modifier = Modifier.padding(top = 8.dp))
        }
    }
}

@Composable
private fun MeetingRow(meeting: MeetingDto, current: Boolean, text: Color, secondary: Color, accent: Color) {
    Row(
        Modifier.fillMaxWidth().background(if (current) accent.copy(alpha = .22f) else Color.Transparent, RoundedCornerShape(14.dp)).padding(14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(time(meeting.startAt), color = if (current) text else secondary, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        Column(Modifier.padding(start = 18.dp)) {
            Text(meeting.topic, color = text, fontSize = 19.sp, maxLines = 1)
            Text("至 ${time(meeting.endAt)} · ${meeting.organizer}", color = secondary, fontSize = 14.sp, modifier = Modifier.padding(top = 4.dp))
        }
    }
}

private fun parseColor(value: String, fallback: Color): Color = runCatching {
    Color(android.graphics.Color.parseColor(value))
}.getOrDefault(fallback)

private fun stateLabel(state: String) = when (state) {
    "in_use" -> "会议中"
    "upcoming" -> "即将开始"
    else -> "空闲中"
}

private fun time(value: String): String = runCatching {
    OffsetDateTime.parse(value).format(DateTimeFormatter.ofPattern("HH:mm"))
}.getOrDefault(value.take(5))

private fun duration(meeting: MeetingDto): String = runCatching {
    val minutes = Duration.between(OffsetDateTime.parse(meeting.startAt), OffsetDateTime.parse(meeting.endAt)).toMinutes()
    when {
        minutes >= 60 && minutes % 60 == 0L -> "${minutes / 60} 小时"
        minutes >= 60 -> "${minutes / 60} 小时 ${minutes % 60} 分钟"
        else -> "$minutes 分钟"
    }
}.getOrDefault("时长未知")
