"""Draw the seven matched vector plates from the saved observations and schedules."""
if __name__=='__main__':
    import map_sheet,profile,approach,landings,bays,crown,evening
    for f in (map_sheet.chart,profile.view_sheet,approach.plate,landings.plate,bays.plate,crown.plate,evening.plate):
        f()
