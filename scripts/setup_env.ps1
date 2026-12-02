# 环境自检（只读）：本机实际版本，不安装任何东西
$ErrorActionPreference = 'Continue'
$env:PATH = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')

"python : " + (python --version 2>&1)
"pip    : " + (((pip --version 2>&1) -split ' from ')[0])
"node   : " + (node -v 2>&1) + "  npm " + (npm -v 2>&1)
"git    : " + (git --version 2>&1)
"mysql  : " + ((& mysql -u root -p123456 -h 127.0.0.1 -N -e "select version()" 2>$null) -join '')
"pip源  : " + (& pip config get global.index-url 2>$null)
"npm源  : " + (& npm config get registry 2>&1)