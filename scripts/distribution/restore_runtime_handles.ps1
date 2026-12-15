# Hold the namespace and deny write/delete sharing on each admitted runtime file.
if (-not ('AssessO08Handle' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class AssessO08Handle
{
    [StructLayout(LayoutKind.Sequential)]
    private struct FileInfo
    {
        public uint Attributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME Created, Accessed, Modified;
        public uint Volume, SizeHigh, SizeLow, Links, IndexHigh, IndexLow;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern SafeFileHandle CreateFile(string path, uint access, uint share, IntPtr security,
        uint disposition, uint flags, IntPtr template);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern uint GetFinalPathNameByHandle(SafeFileHandle handle, StringBuilder name,
        uint capacity, uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetFileInformationByHandle(SafeFileHandle handle, out FileInfo info);

    public static SafeFileHandle Open(string path, bool tree)
    {
        bool directory = System.IO.Directory.Exists(path);
        uint share = tree ? 1u : 3u; // Read, or read/write for ancestors.
        uint readAccess = tree ? 0x80000000u : 0x80u;
        // OPEN_EXISTING, BACKUP_SEMANTICS and OPEN_REPARSE_POINT.
        var handle = CreateFile(path, readAccess, share, IntPtr.Zero, 3, 0x02200000, IntPtr.Zero);
        try
        {
            if (handle.IsInvalid)
                throw new Win32Exception(Marshal.GetLastWin32Error());
            var finalName = new StringBuilder(32768);
            var length = GetFinalPathNameByHandle(handle, finalName, (uint)finalName.Capacity, 0);
            FileInfo info;
            if (length == 0 || length >= finalName.Capacity ||
                !String.Equals(finalName.ToString(), @"\\?\" + path, StringComparison.OrdinalIgnoreCase) ||
                !GetFileInformationByHandle(handle, out info) ||
                (info.Attributes & 0x400) != 0 || (!directory && info.Links != 1))
                throw new InvalidOperationException("O08_UNSAFE_PATH");
            return handle;
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }
}
'@
}
