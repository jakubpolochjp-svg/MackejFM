extends RefCounted
# Wall-clock process-frame intervals, not physics Hz or fixed-fps tests.
# Disabled on headless runs. The 10s window is capped at 2400 frames.
const LIMIT=2400
const WINDOW=10.0
const GOAL_MS=1000./30.
var history: Array[float]=[]
var history_seconds=0.
var previous_us=0
var refresh=0.
var reading={}
var enabled=false
var recording=false
var rows=[]
var elapsed=0.
var benchmark_target=30.
var output=""
var notice=""
var notice_left=0.
# Advisory only: never change quality or simulation without the player.
var advisory_seen={}
var advisory_seconds=0.
var advisory_bad=0
var advisory_frames=0
var advisory_runs=0
var advisory_mode=""
var advisory_text=""
var advisory_left=0.
func configure(real_window:bool):
	enabled=real_window
	advisory_seen.clear();advisory_text="";advisory_left=0.
	clear_window()
func clear_window():
	history.clear()
	history_seconds=0.
	previous_us=0
	refresh=0.
	reading={}
	reset_advisory_window()
func reset_advisory_window():
	advisory_seconds=0.;advisory_bad=0;advisory_frames=0;advisory_runs=0;advisory_mode=""
func pause():
	previous_us=0
	reset_advisory_window()
func summarize(samples:Array)->Dictionary:
	if samples.is_empty():return {}
	var ordered=samples.duplicate();ordered.sort()
	var count=ordered.size()
	var sum=0.
	var slow=0.
	var missed=0
	var slow_count=maxi(1,ceili(count*.01))
	for i in count:
		sum+=float(ordered[i])
		if float(ordered[i])>GOAL_MS:missed+=1
		if i>=count-slow_count:slow+=float(ordered[i])
	return {"count":count,"seconds":sum/1000.,"avg":1000.*count/sum,"min":1000./float(ordered[-1]),"low1":1000.*slow_count/slow,"p95":float(ordered[clampi(ceili(count*.95)-1,0,count-1)]),"max_ms":float(ordered[-1]),"below":missed}
func begin_benchmark(path:String,seconds=30.):
	if not enabled:return false
	recording=true;rows.clear();elapsed=0.;benchmark_target=clampf(seconds,1.,120.)
	output=path;notice="Měření spuštěno • F9 ukončit";notice_left=4.
	previous_us=0
	return true
func stop_benchmark()->bool:
	if not recording:return false
	recording=false
	if rows.is_empty():
		notice="Měření nemá žádné aktivní snímky"
		notice_left=5.
		return false
	var f=FileAccess.open(output,FileAccess.WRITE)
	if f==null:
		notice="Měření se nepodařilo uložit"
		notice_left=6.
		return false
	f.store_csv_line(PackedStringArray(["elapsed_s","frame_ms","mode","economy","window_width","window_height","npc_cars","npc_walkers"]))
	for row in rows:f.store_csv_line(PackedStringArray(row))
	f.close()
	notice="Uloženo: "+output.get_file()
	notice_left=10.
	return true
func observe_advisory(ms:float,mode:String,eco:bool,resolution:Vector2i):
	advisory_left=maxf(0.,advisory_left-ms/1000.)
	if resolution.x<=0 or resolution.y<=0:return
	var key="eco" if eco else "normal"
	var context=key+"|"+mode+"|"+str(resolution)
	if advisory_mode!=context:
		reset_advisory_window();advisory_mode=context
	if advisory_seen.has(key):return
	advisory_seconds+=ms/1000.;advisory_frames+=1
	if ms>GOAL_MS:advisory_bad+=1
	# Require two consecutive 5 active-second windows with repeated missed
	# frames, not one cold-load spike or a pause. Never change quality itself.
	if advisory_seconds>=5.:
		if advisory_frames>=10 and float(advisory_bad)/advisory_frames>=.2:advisory_runs+=1
		else:advisory_runs=0
		advisory_seconds=0.;advisory_frames=0;advisory_bad=0
		if advisory_runs>=2:
			advisory_seen[key]=true;advisory_left=8.
			advisory_text="Výkon: F9 uloží záznam" if eco else "Výkon: zkus F4 úsporný režim"

func observe(now_us:int,active:bool,mode:String,eco:bool,resolution:Vector2i,cars:int,walkers:int):
	if not enabled:return
	if not active:
		pause()
		return
	if previous_us<=0:
		previous_us=now_us
		return
	var ms=(now_us-previous_us)/1000.
	previous_us=now_us
	if not is_finite(ms) or ms<=0.:return
	# Keep long real stalls, not only convenient good frames.
	history.append(ms);history_seconds+=ms/1000.;refresh+=ms/1000.
	while history.size()>1 and (history.size()>LIMIT or history_seconds>WINDOW and history_seconds-history[0]/1000.>=WINDOW):
		history_seconds-=history.pop_front()/1000.
	if refresh>=.5:
		reading=summarize(history)
		refresh=0.
	notice_left=maxf(0.,notice_left-ms/1000.)
	observe_advisory(ms,mode,eco,resolution)
	if recording:
		elapsed+=ms/1000.
		rows.append(["%.4f"%elapsed,"%.4f"%ms,mode,"1" if eco else "0",str(resolution.x),str(resolution.y),str(cars),str(walkers)])
		if elapsed>=benchmark_target or rows.size()>=30000:stop_benchmark()
func label_text()->String:
	if not enabled:return "FPS • headless test, bez měření grafiky"
	var title="VÝKON • posledních cca 10 s"
	if reading.is_empty():title+="\nMěřím…"
	else:
		title+="\nPrůměr %.1f  |  minimum %.1f FPS\n1%% low %.1f FPS  |  P95 %.1f ms\nPod 30 FPS: %d / %d snímků"%[reading.avg,reading.min,reading.low1,reading.p95,reading.below,reading.count]
	if recording:title+="\nF9 • měřím %.1f / %.0f s"%[elapsed,benchmark_target]
	elif notice_left>0.:title+="\n"+notice
	elif advisory_left>0.:title+="\n"+advisory_text
	else:title+="\nF9 • uložit 30 s měření do CSV"
	return title
