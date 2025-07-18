#!/usr/bin/env python3

# rystamps -- monitor script for rybackup, that notifies the systems
#             administrator in case of anomalies, that is if (UTC)
#             timestamps of backups are outdated by NN(h)
# Copyright (C) 2011-2026 Adrian C. <anrxc sysphere.org>

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.


## python2
#from string  import join
#
from sys import argv
from smtplib import SMTP
from socket  import getfqdn
from os.path import getmtime
from os.path import split as pathsplit
from datetime import UTC
#from datetime import timezone
from datetime import datetime
from datetime import timedelta
from email.utils import formatdate as formatdaterfc2822


# Configuration
#
# Backups directory
backups = "/mnt/backup"

# Alarm thresholds per client (in hours)
servers = {
 "apollo" : {
     "hourly" : 36, "daily" : 168, "weekly" : 720
 },
 "columbia" : {
     "hourly" : 24, "daily" : 48,  "weekly" : 168, "monthly" : 720
 },
}

# Alerts mailing settings
host   = getfqdn()
#domn  = "foo.dyndns.bar"
user   = "backups@%s" % host
dest   = "sysadmin@example.org"
relay  = "mail.example.com"
#relay = "localhost"


# Functions
#
# Sending out alerts
def mail(FROM, TO, SUBJECT, BODY):
    ## python2
    #MSG = join((
    #    "Date: %s" % formatdate(localtime=True),
    #    "From: %s" % FROM,
    #    "To: %s" % TO,
    #    "Subject: %s" % SUBJECT,
    #    "",
    #    BODY), "\r\n")
    MSG = "From: %s\nTo: %s\nDate: %s\nSubject: %s\n\n%s\r\n" % (FROM, TO, formatdaterfc2822(localtime=True), SUBJECT, BODY)
    try:
        server = SMTP(relay)
        server.sendmail(FROM, TO, MSG)
        server.quit()
    except:
        pass


# Timestamps comparison
def timecomp(stamp, warn):
    # python <3.12
    #timen = datetime.now(timezone.utc)
    #timeb = datetime.fromtimestamp(stamp, tz=timezone.utc)
    # python >3.12
    timen = datetime.now(UTC)
    timeb = datetime.fromtimestamp(stamp, UTC)
    if (timen - timeb) > timedelta(hours = warn):
        return True


# Performing checks and parsing the output
def main():
    usage  = "Usage: %s [-m|--mail]" % pathsplit(argv[0])[1]
    alarms = []

    for s in list(servers.keys()):
        for ival in list(servers[s].keys()):
            try:
                mtime = getmtime("%s/%s/%s.1" % (backups, s, ival))
            except OSError:
                continue
            if timecomp(int(mtime), servers[s][ival]) == True:
                tab = "\t" if len("%s %s.1" % (s, ival)) > 15 else "\t\t"
                alarms.append("%s %s.1%slast modified on: %s (UTC)" % (
                              s, ival, tab, datetime.fromtimestamp(int(mtime), UTC)))

    if alarms:
        body = "Outdated backups detected:\n\n%s" % "\n".join(alarms)
        try:
            if argv[1] in ['-m', '--mail']:
                #mail(user, dest, host+": backups timestamp status report", body)
                mail(user, dest, "cron: "+host+" backups timestamp status report", body)
                print(body)
            else:
                raise SystemExit(usage)
        except IndexError:
            print(body)

if __name__ == "__main__":
    main()
